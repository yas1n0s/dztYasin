import sys
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHBoxLayout, QVBoxLayout,
    QStatusBar, QMessageBox
)
from PyQt6.QtCore import Qt


class TodoApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Список задач")
        self.resize(600, 400)

        self.conn = sqlite3.connect("tasks.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute(
            "CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, text TEXT, done INTEGER)"
        )
        self.conn.commit()

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout()
        central.setLayout(layout)

        self.input = QLineEdit()
        layout.addWidget(self.input)

        btn_layout = QHBoxLayout()
        layout.addLayout(btn_layout)

        self.add_btn = QPushButton("Добавить")
        self.del_btn = QPushButton("Удалить")
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.del_btn)

        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Задача", "Выполнено"])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

        self.setStatusBar(QStatusBar())

        self.add_btn.clicked.connect(self.add_task)
        self.del_btn.clicked.connect(self.delete_task)
        self.table.cellChanged.connect(self.update_status)

        self.load_tasks()

    def load_tasks(self):
        self.table.blockSignals(True)
        self.table.setRowCount(0)
        self.cursor.execute("SELECT id, text, done FROM tasks")
        for task_id, text, done in self.cursor.fetchall():
            row = self.table.rowCount()
            self.table.insertRow(row)

            item_text = QTableWidgetItem(text)
            item_text.setData(Qt.ItemDataRole.UserRole, task_id)
            self.table.setItem(row, 0, item_text)

            item_done = QTableWidgetItem()
            item_done.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
            item_done.setCheckState(Qt.CheckState.Checked if done else Qt.CheckState.Unchecked)
            self.table.setItem(row, 1, item_done)

        self.table.blockSignals(False)

    def add_task(self):
        text = self.input.text().strip()
        if not text:
            return
        self.cursor.execute("INSERT INTO tasks (text, done) VALUES (?, ?)", (text, 0))
        self.conn.commit()
        self.input.clear()
        self.load_tasks()
        self.statusBar().showMessage("Задача добавлена")

    def delete_task(self):
        row = self.table.currentRow()
        if row < 0:
            return
        item = self.table.item(row, 0)
        task_id = item.data(Qt.ItemDataRole.UserRole)
        self.cursor.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        self.conn.commit()
        self.load_tasks()
        self.statusBar().showMessage("Задача удалена")

    def update_status(self, row, column):
        if column != 1:
            return
        item = self.table.item(row, 1)
        task_item = self.table.item(row, 0)
        task_id = task_item.data(Qt.ItemDataRole.UserRole)
        done = 1 if item.checkState() == Qt.CheckState.Checked else 0
        self.cursor.execute("UPDATE tasks SET done=? WHERE id=?", (done, task_id))
        self.conn.commit()
        self.statusBar().showMessage("Статус обновлён")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TodoApp()
    window.show()
    sys.exit(app.exec())
