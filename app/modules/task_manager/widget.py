from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QDateEdit, QTableWidget, QTableWidgetItem, QMessageBox,
    QHeaderView, QDialog, QFormLayout, QTextEdit
)
from app.services.task_service import create_task, list_tasks, update_task, complete_task, delete_task

class TaskDialog(QDialog):
    def __init__(self, parent=None, task=None):
        super().__init__(parent)
        self.setWindowTitle("AstraOS • Task")
        self.setMinimumWidth(380)
        self.task = task
        layout = QFormLayout(self)
        self.title = QLineEdit(task["title"] if task else "")
        self.description = QTextEdit(task["description"] if task else "")
        self.description.setMaximumHeight(90)
        self.priority = QComboBox()
        self.priority.addItems(["low", "medium", "high"])
        if task:
            self.priority.setCurrentText(task["priority"])
        self.due = QDateEdit()
        self.due.setCalendarPopup(True)
        self.due.setDisplayFormat("yyyy-MM-dd")
        self.due.setSpecialValueText("No due date")
        self.due.setDate(self.due.minimumDate())
        if task and task.get("due_date"):
            from PySide6.QtCore import QDate
            d = QDate.fromString(task["due_date"], "yyyy-MM-dd")
            if d.isValid(): self.due.setDate(d)
        layout.addRow("Task title", self.title)
        layout.addRow("Description", self.description)
        layout.addRow("Priority", self.priority)
        layout.addRow("Due date", self.due)
        buttons = QHBoxLayout()
        save = QPushButton("Save task")
        cancel = QPushButton("Cancel")
        save.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)
        buttons.addWidget(save); buttons.addWidget(cancel)
        layout.addRow(buttons)

class TaskManagerWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("TaskManagerWidget")
        root = QVBoxLayout(self)
        heading = QLabel("Task Manager")
        heading.setStyleSheet("font-size:24px;font-weight:700;")
        root.addWidget(heading)
        bar = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search tasks...")
        self.status = QComboBox(); self.status.addItems(["all", "pending", "completed"])
        self.priority_filter = QComboBox(); self.priority_filter.addItems(["all", "low", "medium", "high"])
        add = QPushButton("+ New task")
        bar.addWidget(self.search); bar.addWidget(self.status); bar.addWidget(self.priority_filter); bar.addWidget(add)
        root.addLayout(bar)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Task", "Priority", "Due date", "Status", "ID"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.setColumnHidden(4, True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        root.addWidget(self.table)
        actions = QHBoxLayout()
        edit = QPushButton("Edit"); done = QPushButton("Mark complete"); delete = QPushButton("Delete")
        for b in (edit, done, delete): actions.addWidget(b)
        root.addLayout(actions)
        add.clicked.connect(self.add_task); edit.clicked.connect(self.edit_task)
        done.clicked.connect(self.finish_task); delete.clicked.connect(self.remove_task)
        self.search.textChanged.connect(self.refresh)
        self.status.currentTextChanged.connect(self.refresh)
        self.priority_filter.currentTextChanged.connect(self.refresh)
        self.setStyleSheet("""
        QWidget { color:#e9eefb; }
        QLineEdit,QComboBox,QDateEdit,QTextEdit,QTableWidget { background:#182235;border:1px solid #34435d;border-radius:8px;padding:7px; }
        QPushButton { background:#5865f2;color:white;border:0;border-radius:8px;padding:9px 14px;font-weight:600; }
        QPushButton:hover { background:#7480ff; }
        """)
        self.refresh()

    def selected_id(self):
        row = self.table.currentRow()
        return int(self.table.item(row, 4).text()) if row >= 0 else None

    def refresh(self):
        kwargs = {"search": self.search.text().strip() or None}
        if self.status.currentText() != "all": kwargs["status"] = self.status.currentText()
        if self.priority_filter.currentText() != "all": kwargs["priority"] = self.priority_filter.currentText()
        tasks = list_tasks(**kwargs)
        self.table.setRowCount(len(tasks))
        for r, task in enumerate(tasks):
            values = [task["title"], task["priority"], task.get("due_date") or "—", task["status"], str(task["id"])]
            for c, value in enumerate(values):
                self.table.setItem(r, c, QTableWidgetItem(str(value)))

    def add_task(self):
        dialog = TaskDialog(self)
        if dialog.exec():
            title = dialog.title.text().strip()
            if not title:
                QMessageBox.warning(self, "Validation", "Task title is required."); return
            due = dialog.due.date().toString("yyyy-MM-dd") if dialog.due.date() != dialog.due.minimumDate() else None
            create_task(title, dialog.description.toPlainText(), dialog.priority.currentText(), due)
            self.refresh()

    def edit_task(self):
        task_id = self.selected_id()
        if task_id is None: return
        task = next((t for t in list_tasks() if t["id"] == task_id), None)
        if not task: return
        dialog = TaskDialog(self, task)
        if dialog.exec():
            due = dialog.due.date().toString("yyyy-MM-dd") if dialog.due.date() != dialog.due.minimumDate() else None
            update_task(task_id, title=dialog.title.text().strip(), description=dialog.description.toPlainText(), priority=dialog.priority.currentText(), due_date=due)
            self.refresh()

    def finish_task(self):
        task_id = self.selected_id()
        if task_id is not None:
            complete_task(task_id); self.refresh()

    def remove_task(self):
        task_id = self.selected_id()
        if task_id is None: return
        if QMessageBox.question(self, "Confirm delete", "Delete this task permanently?") == QMessageBox.Yes:
            delete_task(task_id); self.refresh()
