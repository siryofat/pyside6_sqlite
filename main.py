# pyside6_runs_by_name.py
# PySide6 example: list runs by 'name' (ordered by run_id) and show details.
# Run: python pyside6_runs_by_name.py

import os
import sys

from PySide6.QtCore import QModelIndex, Qt
from PySide6.QtSql import QSqlDatabase, QSqlQuery, QSqlQueryModel
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QInputDialog,
    QListView,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

DB_PATH = "./mydata2.db"
CONN_NAME = "main"


def ensure_connection(db_path: str) -> QSqlDatabase:
    if not QSqlDatabase.contains(CONN_NAME):
        db = QSqlDatabase.addDatabase("QSQLITE", CONN_NAME)
    else:
        db = QSqlDatabase.database(CONN_NAME)
    db.setDatabaseName(db_path)
    if not db.open():
        raise RuntimeError(f"Failed to open DB at {db_path}: {db.lastError().text()}")
    return db


def setup_schema_and_seed(db: QSqlDatabase) -> None:
    q = QSqlQuery(db)

    # Create runs with 'name' column
    q.exec(
        """
        CREATE TABLE IF NOT EXISTS runs (
            run_id INTEGER PRIMARY KEY,
            name TEXT,              -- new editable name
            created_at TEXT
        );
        """
    )

    # Create details table
    q.exec(
        """
        CREATE TABLE IF NOT EXISTS run_details (
            run_id INTEGER,
            key TEXT,
            value TEXT,
            FOREIGN KEY(run_id) REFERENCES runs(run_id)
        );
        """
    )

    # Seed if empty
    q.exec("SELECT COUNT(*) FROM runs;")
    empty = q.next() and q.value(0) == 0
    if empty:
        q.exec(
            "INSERT INTO runs(run_id, name, created_at) VALUES (1, 'Alpha', '2025-01-01');"
        )
        q.exec(
            "INSERT INTO runs(run_id, name, created_at) VALUES (2, 'Beta',  '2025-02-02');"
        )
        q.exec(
            "INSERT INTO runs(run_id, name, created_at) VALUES (3, 'Gamma', '2025-03-03');"
        )

        q.exec(
            "INSERT INTO run_details(run_id, key, value) VALUES (1, 'status', 'ok');"
        )
        q.exec(
            "INSERT INTO run_details(run_id, key, value) VALUES (1, 'duration', '12s');"
        )
        q.exec(
            "INSERT INTO run_details(run_id, key, value) VALUES (2, 'status', 'fail');"
        )
        q.exec(
            "INSERT INTO run_details(run_id, key, value) VALUES (3, 'status', 'ok');"
        )
        q.exec(
            "INSERT INTO run_details(run_id, key, value) VALUES (3, 'notes', 're-run');"
        )


class RunsWidget(QWidget):
    def __init__(self, db: QSqlDatabase):
        super().__init__()
        self.db = db
        self.setWindowTitle("Runs by Name")

        self.list_view = QListView()
        self.detail = QTextEdit()
        self.detail.setReadOnly(True)

        # Optional: a button to rename the selected run (edit the 'name' field)
        self.rename_btn = QPushButton("Rename selected…")
        self.rename_btn.clicked.connect(self.rename_selected)

        top = QVBoxLayout(self)
        top.addWidget(self.list_view)
        btns = QHBoxLayout()
        btns.addWidget(self.rename_btn)
        btns.addStretch(1)
        top.addLayout(btns)
        top.addWidget(self.detail)

        # Query model: select name (for display) and run_id (hidden second column)
        self.model = QSqlQueryModel(self)
        self.refresh_model()

        self.list_view.setModel(self.model)
        # Show only the display column (col 0 = name); col 1 (run_id) is hidden implicitly by QListView

        self.list_view.clicked.connect(self.on_item_clicked)

    def refresh_model(self):
        # Order by run_id, select both name and run_id so we can retrieve id on click
        self.model.setQuery(
            """
            SELECT name, run_id
            FROM runs
            ORDER BY run_id;
            """,
            self.db,
        )
        err = self.model.lastError()
        if err.isValid():
            QMessageBox.critical(self, "DB Error", err.text())

    def current_run_id(self, index: QModelIndex) -> int | None:
        if not index.isValid():
            return None
        # Column 1 in the model holds run_id
        rid = index.sibling(index.row(), 1).data(Qt.DisplayRole)
        try:
            return int(rid)
        except (TypeError, ValueError):
            return None

    def on_item_clicked(self, index: QModelIndex):
        rid = self.current_run_id(index)
        if rid is None:
            self.detail.setText("(invalid selection)")
            return
        self.load_run_details(rid)

    def load_run_details(self, run_id: int):
        q = QSqlQuery(self.db)
        q.prepare(
            """
            SELECT key, value
            FROM run_details
            WHERE run_id = :rid
            ORDER BY key;
            """
        )
        q.bindValue(":rid", run_id)
        if not q.exec():
            QMessageBox.critical(self, "DB Error", q.lastError().text())
            return

        # Also fetch the run name for the header (optional)
        name = self.fetch_run_name(run_id)

        header = f"Run {run_id} ({name}) details:" if name else f"Run {run_id} details:"
        lines = [header]
        has_rows = False
        while q.next():
            has_rows = True
            key = q.value(0)
            val = q.value(1)
            lines.append(f"- {key}: {val}")
        if not has_rows:
            lines.append("(no details found)")
        self.detail.setText("\n".join(lines))

    def fetch_run_name(self, run_id: int) -> str | None:
        q = QSqlQuery(self.db)
        q.prepare("SELECT name FROM runs WHERE run_id = :rid;")
        q.bindValue(":rid", run_id)
        if not q.exec():
            return None
        if q.next():
            return q.value(0)
        return None

    def rename_selected(self):
        # Allow editing 'name' for the currently selected item
        idx = self.list_view.currentIndex()
        rid = self.current_run_id(idx)
        if rid is None:
            QMessageBox.information(self, "Rename", "Select a run first.")
            return

        old_name = idx.sibling(idx.row(), 0).data(Qt.DisplayRole) or ""
        new_name, ok = QInputDialog.getText(
            self, "Rename Run", "New name:", text=str(old_name)
        )
        if not ok or new_name.strip() == "":
            return

        q = QSqlQuery(self.db)
        q.prepare("UPDATE runs SET name = :name WHERE run_id = :rid;")
        q.bindValue(":name", new_name.strip())
        q.bindValue(":rid", rid)
        if not q.exec():
            QMessageBox.critical(self, "DB Error", q.lastError().text())
            return

        # Refresh the list so the new name shows up
        self.refresh_model()
        self.load_run_details(rid)


def main():
    app = QApplication(sys.argv)
    first_time = not os.path.exists(DB_PATH)
    db = ensure_connection(DB_PATH)
    setup_schema_and_seed(db)

    w = RunsWidget(db)
    w.resize(520, 420)
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
