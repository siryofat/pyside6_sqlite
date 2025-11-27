import sqlite3

from PySide6 import QtWidgets


class Widget(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SQLite Database")
        self.setGeometry(100, 100, 500, 100)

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
