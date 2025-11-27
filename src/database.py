import sqlite3

from PySide6 import QtWidgets


class Widget(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SQLite Database")
        self.setGeometry(100, 100, 500, 100)

        self._setup_layout()

    def _setup_layout(self):
        # add data button:
        btn_add_data = QtWidgets.QPushButton("Add new row")
        btn_add_data.clicked.connect(self.add_data)

        # update data button:
        btn_update_data = QtWidgets.QPushButton("Update selected row")
        btn_update_data.clicked.connect(self.update_data)

        # button horizonta layout:
        h_layout_btn = QtWidgets.QHBoxLayout()
        h_layout_btn.addWidget(btn_add_data)
        h_layout_btn.addWidget(btn_update_data)

        # Create labels:
        name_label = QtWidgets.QLabel("Name: ")
        profession_label = QtWidgets.QLabel("Profession: ")
        address_label = QtWidgets.QLabel("Address: ")
        age_label = QtWidgets.QLabel("Age: ")

        # Create line edits:
        self.name_line_edit = QtWidgets.QLineEdit()
        self.profession_line_edit = QtWidgets.QLineEdit()
        self.address_line_edit = QtWidgets.QLineEdit()
        self.age_line_edit = QtWidgets.QLineEdit()

        # align name label to line edits:
        h_layout_name = QtWidgets.QHBoxLayout()
        h_layout_name.addWidget(name_label)
        h_layout_name.addWidget(self.name_line_edit)

        # align profession label to line edits:
        h_layout_profession = QtWidgets.QHBoxLayout()
        h_layout_profession.addWidget(profession_label)
        h_layout_profession.addWidget(self.profession_line_edit)

        # align address label to line edits:
        h_layout_address = QtWidgets.QHBoxLayout()
        h_layout_address.addWidget(address_label)
        h_layout_address.addWidget(self.address_line_edit)

        # align age label to line edits:
        h_layout_age = QtWidgets.QHBoxLayout()
        h_layout_age.addWidget(age_label)
        h_layout_age.addWidget(self.age_line_edit)

        # form layout:
        form_layout = QtWidgets.QVBoxLayout()
        form_layout.addLayout(h_layout_name)
        form_layout.addLayout(h_layout_profession)
        form_layout.addLayout(h_layout_address)
        form_layout.addLayout(h_layout_age)
        form_layout.addLayout(h_layout_btn)

        add_form = QtWidgets.QGroupBox("Add New employee")
        add_form.setLayout(form_layout)

        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(add_form)
        self.setLayout(layout)

    def create_connection(self):
        pass

    def insert_data(self):
        pass

    def add_data(self):
        pass

    def load_data(self):
        pass

    def call_data(self):
        pass

    def update_data(self):
        pass

    def delete_data(self):
        pass
