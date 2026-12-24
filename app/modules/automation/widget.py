from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFileDialog, QTableWidget, QTableWidgetItem, QMessageBox
from app.modules.automation.service import build_organization_plan, execute_organization_plan

class AutomationWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.folder = None; self.plan = []
        root = QVBoxLayout(self)
        title = QLabel("Automation Center"); title.setStyleSheet("font-size:25px;font-weight:700;")
        root.addWidget(title)
        note = QLabel("Preview file organization first. Files move only after explicit confirmation; nothing is deleted.")
        note.setWordWrap(True); note.setObjectName("muted"); root.addWidget(note)
        row = QHBoxLayout()
        self.folder_label = QLabel("No folder selected")
        choose = QPushButton("Choose folder"); choose.clicked.connect(self.choose_folder)
        preview = QPushButton("Preview organization"); preview.clicked.connect(self.preview)
        self.run_button = QPushButton("Confirm and organize"); self.run_button.setEnabled(False); self.run_button.clicked.connect(self.execute)
        row.addWidget(self.folder_label, 1); row.addWidget(choose); row.addWidget(preview); row.addWidget(self.run_button)
        root.addLayout(row)
        self.table = QTableWidget(0, 3); self.table.setHorizontalHeaderLabels(["File", "Category", "Destination"])
        self.table.horizontalHeader().setStretchLastSection(True); self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        root.addWidget(self.table)
        self.status = QLabel("Choose a folder to begin."); self.status.setWordWrap(True); root.addWidget(self.status)

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose folder to organize")
        if folder:
            self.folder = folder; self.folder_label.setText(folder); self.plan = []
            self.table.setRowCount(0); self.run_button.setEnabled(False)
            self.status.setText("Folder selected. Click Preview organization.")

    def preview(self):
        if not self.folder:
            QMessageBox.information(self, "Choose folder", "Please choose a folder first."); return
        try:
            self.plan = build_organization_plan(self.folder)
            self.table.setRowCount(len(self.plan))
            for i, item in enumerate(self.plan):
                self.table.setItem(i,0,QTableWidgetItem(item["source"].replace("\\\\","/").split("/")[-1]))
                self.table.setItem(i,1,QTableWidgetItem(item["category"]))
                self.table.setItem(i,2,QTableWidgetItem(item["destination"]))
            ready = sum(x["status"] == "ready" for x in self.plan)
            self.status.setText(f'Preview: {len(self.plan)} files; {ready} ready. No files have moved.')
            self.run_button.setEnabled(ready > 0)
        except Exception as exc:
            QMessageBox.critical(self, "Preview failed", str(exc))

    def execute(self):
        if not self.plan: return
        answer = QMessageBox.question(self, "Confirm organization",
            f"Move files in this folder?\\n{self.folder}\\n\\nExisting destinations will be skipped. No files are deleted.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if answer != QMessageBox.StandardButton.Yes: return
        try:
            result = execute_organization_plan(self.plan, confirm=True)
            self.status.setText(f'Moved {len(result["moved"])}; skipped {len(result["skipped"])}. No files were deleted.')
            self.plan = []; self.run_button.setEnabled(False)
        except Exception as exc:
            QMessageBox.critical(self, "Automation failed", str(exc))
