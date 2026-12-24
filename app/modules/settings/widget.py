from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QPushButton, QListWidget, QMessageBox, QFileDialog
)
from app.core.config import BACKUP_DIR
from app.services.settings_service import get_setting, set_setting
from app.modules.settings.backup_service import create_backup, list_backups, restore_backup

class SettingsWidget(QWidget):
    theme_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        heading = QLabel("Settings & Backup")
        heading.setStyleSheet("font-size:25px;font-weight:700;")
        root.addWidget(heading)
        root.addWidget(QLabel("Personalize AstraOS and protect your local application data."))

        theme_row = QHBoxLayout()
        theme_row.addWidget(QLabel("Appearance"))
        self.theme = QComboBox()
        self.theme.addItems(["Dark Theme", "Light Theme"])
        saved = get_setting("theme", "dark")
        self.theme.setCurrentIndex(1 if saved == "light" else 0)
        self.theme.currentIndexChanged.connect(self.change_theme)
        theme_row.addWidget(self.theme)
        theme_row.addStretch()
        root.addLayout(theme_row)

        root.addWidget(QLabel("Local backups"))
        root.addWidget(QLabel(f"Backup folder: {BACKUP_DIR}"))
        actions = QHBoxLayout()
        create = QPushButton("Create backup now")
        create.clicked.connect(self.make_backup)
        restore = QPushButton("Restore selected backup")
        restore.clicked.connect(self.restore_selected)
        refresh = QPushButton("Refresh list")
        refresh.clicked.connect(self.refresh_backups)
        actions.addWidget(create)
        actions.addWidget(restore)
        actions.addWidget(refresh)
        root.addLayout(actions)
        self.backups = QListWidget()
        root.addWidget(self.backups, 1)
        self.status = QLabel("Backups are stored locally on this computer.")
        self.status.setObjectName("muted")
        self.status.setWordWrap(True)
        root.addWidget(self.status)
        self.refresh_backups()

    def set_theme(self, theme):
        target = 1 if theme == "light" else 0
        if self.theme.currentIndex() != target:
            self.theme.blockSignals(True)
            self.theme.setCurrentIndex(target)
            self.theme.blockSignals(False)

    def change_theme(self, index):
        theme = "light" if index == 1 else "dark"
        set_setting("theme", theme)
        self.theme_changed.emit(theme)

    def refresh_backups(self):
        self.backups.clear()
        for path in list_backups():
            self.backups.addItem(str(path))
        if self.backups.count() == 0:
            self.backups.addItem("No backups yet")

    def make_backup(self):
        try:
            path = create_backup()
            self.status.setText(f"Backup created: {path}")
            self.refresh_backups()
        except Exception as exc:
            QMessageBox.critical(self, "Backup failed", str(exc))

    def restore_selected(self):
        item = self.backups.currentItem()
        if item is None or item.text() == "No backups yet":
            QMessageBox.information(self, "Select backup", "Choose a backup from the list first.")
            return
        path = item.text()
        answer = QMessageBox.warning(
            self, "Confirm restore",
            "Restore this backup? Current database will be copied to a .pre_restore.bak file first.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            restored = restore_backup(path)
            self.status.setText(f"Database restored from: {restored}. Restart AstraOS if existing pages show old data.")
        except Exception as exc:
            QMessageBox.critical(self, "Restore failed", str(exc))
