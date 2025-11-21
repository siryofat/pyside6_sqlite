# pyside6_sqlite_listview.py
# Requires: PySide6
# Run: python pyside6_sqlite_listview.py

import os
import sys

from PySide6.QtCore import QModelIndex, Qt
from PySide6.QtSql import QSqlDatabase, QSqlQuery, QSqlTableModel
from PySide6.QtWidgets import (
    QApplication,
    QListView,
    QMessageBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

DB_PATH = "./mydata.db"


def ensure_connection(db_path: str) -> QSqlDatabase:
    if not QSqlDatabase.contains("main"):
        db = QSqlDatabase.addDatabase("QSQLITE", "main")
    else:
        db = QSqlDatabase.database("main")

    db.setDatabaseName(db_path)
    if not db.open():
        raise RuntimeError(f"Failed to open DB at {db_path}: {db.lastError().text()}")
    return db


def setup_example_schema(db: QSqlDatabase) -> None:
    # Helper to create example tables if they don't exist
    q = QSqlQuery(db)
    q.exec(
        """
        CREATE TABLE IF NOT EXISTS runs (
            run_id INTEGER PRIMARY KEY,
            created_at TEXT
        );
        """
    )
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
    # Seed some data if empty
    q.exec("SELECT COUNT(*) FROM runs;")
    if q.next() and q.value(0) == 0:
        q.exec("INSERT INTO runs(run_id, created_at) VALUES (1, '2025-01-01');")
        q.exec("INSERT INTO runs(run_id, created_at) VALUES (2, '2025-02-02');")
        q.exec("INSERT INTO runs(run_id, created_at) VALUES (3, '2025-03-03');")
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
        self.setWindowTitle("Runs Browser")

        self.list_view = QListView()
        self.detail = QTextEdit()
        self.detail.setReadOnly(True)

        layout = QVBoxLayout(self)
        layout.addWidget(self.list_view)
        layout.addWidget(self.detail)

        # Model to list run_ids from runs table
        self.model = QSqlTableModel(self, db)
        self.model.setTable("runs")
        # Only select the columns you want to show; some drivers need setEditStrategy before select
        self.model.setEditStrategy(QSqlTableModel.OnManualSubmit)
        self.model.select()

        # Optional: show only run_id in the view
        # You can hide columns by using a QTableView; with QListView,
        # we can expose a single column via a proxy model or use a QSqlQueryModel.
        # Simpler: switch to QSqlQueryModel for a single-column list.
        # For demonstration, keep QSqlTableModel and set the display role via a wrapper model.
        # But the simplest approach is to use QSqlQueryModel directly:

        from PySide6.QtSql import QSqlQueryModel

        self.query_model = QSqlQueryModel(self)
        self.query_model.setQuery("SELECT run_id FROM runs ORDER BY run_id;", db)
        self.list_view.setModel(self.query_model)

        # Handle clicks/selections
        self.list_view.clicked.connect(self.on_item_clicked)

    def on_item_clicked(self, index: QModelIndex):
        if not index.isValid():
            return
        # The model has one column: run_id
        run_id = index.data(Qt.DisplayRole)
        self.load_run_details(run_id)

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

        lines = [f"Run {run_id} details:"]
        has_rows = False
        while q.next():
            has_rows = True
            key = q.value(0)
            val = q.value(1)
            lines.append(f"- {key}: {val}")

        if not has_rows:
            lines.append("(no details found)")

        self.detail.setText("\n".join(lines))


def main():
    app = QApplication(sys.argv)

    # Ensure DB exists; create if missing
    first_time = not os.path.exists(DB_PATH)
    db = ensure_connection(DB_PATH)
    if first_time:
        setup_example_schema(db)

    w = RunsWidget(db)
    w.resize(480, 360)
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
