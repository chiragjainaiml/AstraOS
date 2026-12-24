from pathlib import Path

import psutil

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget,
    QGridLayout, QComboBox, QProgressBar, QScrollArea
)

from app.core.database import (
    initialize_database,
    get_connection
)
from app.core.logger import get_logger
from app.modules.system_monitor.advanced_widget import AdvancedSystemMonitorWidget
from app.modules.automation.widget import AutomationWidget
from app.modules.assistant.widget import AssistantWidget
from app.modules.file_manager.widget import FileManagerWidget
from app.modules.task_manager.widget import TaskManagerWidget
from app.modules.app_launcher.widget import AppLauncherWidget
from app.modules.system_monitor.widget import SystemMonitorWidget
from app.modules.settings.widget import SettingsWidget
from app.services.settings_service import get_setting, set_setting


logger = get_logger("AstraOS.UI")



DARK_STYLE = """
QMainWindow, QWidget#central {
    background: #10131c; color: #eef2ff; font-family: 'Segoe UI';
}
QWidget { font-family: 'Segoe UI'; font-size: 13px; }
QFrame#sidebar {
    background: #11182b; border-right: 1px solid #25304a;
}
QLabel { color: #eef2ff; }
QLabel#muted { color: #94a3c4; }
QLabel#brand {
    font-size: 25px; font-weight: 800; color: #a99bff;
    padding: 12px 8px; letter-spacing: 1px;
}
QPushButton {
    background: transparent; color: #b9c4df; border: 1px solid transparent;
    border-radius: 11px; padding: 12px 13px; text-align: left;
    font-size: 13px; font-weight: 600;
}
QPushButton:hover { background: #202b48; color: #ffffff; border-color: #344365; }
QPushButton#active {
    background: #30285d; color: #c9c0ff; border: 1px solid #6557b8;
    font-weight: 800;
}
QPushButton#quick {
    background: #1a2540; color: #e6eaff; border: 1px solid #334365;
    border-radius: 13px; padding: 16px; min-height: 42px;
}
QPushButton#quick:hover { background: #29365b; border-color: #8b7cff; }
QFrame#card {
    background: #151f35; border: 1px solid #2b3a5b; border-radius: 16px;
}
QProgressBar {
    background: #273451; border: none; border-radius: 5px;
    height: 9px; text-align: center;
}
QProgressBar::chunk { background: #8b7cff; border-radius: 5px; }
QComboBox {
    background: #1b2742; color: #f3f5ff; border: 1px solid #3b4b70;
    padding: 9px 13px; border-radius: 9px; min-width: 115px;
}
QComboBox QAbstractItemView { background: #1b2742; color: #f3f5ff; selection-background-color: #5145a5; }
QLineEdit, QTextEdit, QPlainTextEdit, QListWidget, QTableWidget, QTreeWidget {
    background: #121b30; color: #edf1ff; border: 1px solid #30405f;
    border-radius: 9px; padding: 7px; selection-background-color: #5145a5;
}
QHeaderView::section { background: #202d49; color: #dce4ff; padding: 8px; border: 0; }
QScrollBar:vertical { background: #11182b; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #46577e; border-radius: 5px; min-height: 24px; }
QToolTip { background: #202d49; color: white; border: 1px solid #6475a1; padding: 5px; }
"""



LIGHT_STYLE = """
QMainWindow, QWidget#central {
    background: #f4f6fb; color: #182238; font-family: 'Segoe UI';
}
QWidget { font-family: 'Segoe UI'; font-size: 13px; }
QFrame#sidebar { background: #ffffff; border-right: 1px solid #dce3f0; }
QLabel { color: #182238; }
QLabel#muted { color: #66738e; }
QLabel#brand { font-size: 25px; font-weight: 800; color: #5b4acb; padding: 12px 8px; letter-spacing: 1px; }
QPushButton {
    background: transparent; color: #485675; border: 1px solid transparent;
    border-radius: 11px; padding: 12px 13px; text-align: left; font-size: 13px; font-weight: 600;
}
QPushButton:hover { background: #eef1fb; color: #27204f; border-color: #d9def1; }
QPushButton#active { background: #e9e5ff; color: #5140b4; border: 1px solid #c8c0ff; font-weight: 800; }
QPushButton#quick { background: #ffffff; color: #283657; border: 1px solid #dbe2f1; border-radius: 13px; padding: 16px; min-height: 42px; }
QPushButton#quick:hover { background: #f0edff; border-color: #a79aff; }
QFrame#card { background: #ffffff; border: 1px solid #dfe6f2; border-radius: 16px; }
QProgressBar { background: #e8edf6; border: none; border-radius: 5px; height: 9px; }
QProgressBar::chunk { background: #6c5ce7; border-radius: 5px; }
QComboBox { background: white; color: #182238; border: 1px solid #d5deed; padding: 9px 13px; border-radius: 9px; min-width: 115px; }
QComboBox QAbstractItemView { background: white; color: #182238; selection-background-color: #e3dfff; }
QLineEdit, QTextEdit, QPlainTextEdit, QListWidget, QTableWidget, QTreeWidget { background: white; color: #182238; border: 1px solid #d5deed; border-radius: 9px; padding: 7px; selection-background-color: #e3dfff; }
QHeaderView::section { background: #edf1f8; color: #35415d; padding: 8px; border: 0; }
QScrollBar:vertical { background: #eef2f8; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #b9c4d8; border-radius: 5px; min-height: 24px; }
QToolTip { background: #ffffff; color: #182238; border: 1px solid #b9c4d8; padding: 5px; }
"""



class DashboardWidget(QWidget):

    def __init__(self, navigate_callback):
        super().__init__()

        self.navigate_callback = navigate_callback
        self.metric_labels = {}
        self.metric_bars = {}

        initialize_database()
        self.build_ui()
        self.refresh_dashboard()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_dashboard)
        self.timer.start(3000)

    def build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(4, 6, 4, 6)

        heading = QLabel("Good to see you. Welcome to AstraOS")
        heading.setStyleSheet(
            "font-size: 27px; font-weight: 800; color: #9f91ff; padding-top: 4px;"
        )
        layout.addWidget(heading)

        subtitle = QLabel(
            "Your command centre for productivity, files and system health."
        )
        subtitle.setObjectName("muted")
        layout.addWidget(subtitle)

        section = QLabel("System Overview")
        section.setStyleSheet(
            "font-size: 19px; font-weight: bold;"
        )
        layout.addWidget(section)

        grid = QGridLayout()
        grid.setSpacing(15)
        grid.setContentsMargins(0, 2, 0, 2)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setRowMinimumHeight(0, 155)
        grid.setRowMinimumHeight(1, 155)

        self.add_metric_card(
            grid, 0, "CPU USAGE", "cpu"
        )
        self.add_metric_card(
            grid, 1, "MEMORY USAGE", "memory"
        )
        self.add_metric_card(
            grid, 2, "DISK USAGE", "disk"
        )
        self.add_metric_card(
            grid, 3, "BATTERY", "battery"
        )

        layout.addLayout(grid)

        quick_heading = QLabel("Quick Actions")
        quick_heading.setStyleSheet(
            "font-size: 19px; font-weight: bold;"
        )
        layout.addWidget(quick_heading)

        quick_layout = QGridLayout()
        quick_layout.setSpacing(12)

        actions = [
            ("Open AI Assistant", 1),
            ("Manage Files", 2),
            ("Create Tasks", 3),
            ("View System", 5),
        ]

        for index, (label, page) in enumerate(actions):
            button = QPushButton(label)
            button.setObjectName("quick")
            button.setMinimumHeight(62)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(
                lambda checked=False, p=page: self.open_action(p)
            )
            quick_layout.addWidget(button, index // 2, index % 2)

        layout.addLayout(quick_layout)

        activity_heading = QLabel("Recent Activity")
        activity_heading.setStyleSheet(
            "font-size: 19px; font-weight: bold;"
        )
        layout.addWidget(activity_heading)

        self.activity_container = QFrame()
        self.activity_container.setObjectName("card")
        self.activity_layout = QVBoxLayout(
            self.activity_container
        )
        self.activity_layout.setContentsMargins(16, 12, 16, 12)

        layout.addWidget(self.activity_container)
        layout.addStretch()

    def add_metric_card(self, grid, column, title, key):
        card = QFrame()
        card.setObjectName("card")
        card.setMinimumHeight(155)
        card.setMaximumHeight(170)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 13, 16, 13)

        title_label = QLabel(title)
        title_label.setObjectName("muted")
        title_label.setStyleSheet(
            "font-size: 11px; font-weight: bold;"
        )

        value_label = QLabel("Loading...")
        value_label.setStyleSheet(
            "font-size: 27px; font-weight: 800; padding: 4px 0;"
        )

        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(0)
        bar.setTextVisible(False)

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        card_layout.addWidget(bar)

        self.metric_labels[key] = value_label
        self.metric_bars[key] = bar

        grid.addWidget(card, column // 2, column % 2)

    def open_action(self, page):
        self.record_activity(
            "Quick Action",
            f"Opened page {page}"
        )
        self.navigate_callback(page)

    def record_activity(self, action, details):
        try:
            with get_connection() as connection:
                connection.execute(
                    """
                    INSERT INTO activity_logs (action, details)
                    VALUES (?, ?)
                    """,
                    (action, details)
                )
            self.refresh_activity()

        except Exception:
            logger.exception("Could not record activity")

    def refresh_activity(self):
        while self.activity_layout.count():
            item = self.activity_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        try:
            with get_connection() as connection:
                rows = connection.execute(
                    """
                    SELECT action, details, created_at
                    FROM activity_logs
                    ORDER BY id DESC
                    LIMIT 5
                    """
                ).fetchall()

            if not rows:
                label = QLabel("No recent activity yet.")
                label.setObjectName("muted")
                self.activity_layout.addWidget(label)
                return

            for row in rows:
                text = QLabel(
                    f"{row['action']} — {row['details']}"
                    f"\n{row['created_at']}"
                )
                text.setWordWrap(True)
                self.activity_layout.addWidget(text)

        except Exception:
            logger.exception("Could not load recent activity")

    def refresh_dashboard(self):
        try:
            cpu = psutil.cpu_percent(interval=None)

            memory = psutil.virtual_memory()
            disk = psutil.disk_usage(
                Path.home().anchor
            )

            self.update_metric("cpu", cpu)

            self.update_metric(
                "memory", memory.percent
            )

            self.update_metric(
                "disk", disk.percent
            )

            battery = psutil.sensors_battery()

            if battery is None:
                self.metric_labels["battery"].setText(
                    "Not available"
                )
                self.metric_bars["battery"].setValue(0)
            else:
                self.update_metric(
                    "battery", battery.percent
                )

        except Exception:
            logger.exception("System metrics refresh failed")

        self.refresh_activity()

    def update_metric(self, key, value):
        percentage = max(0, min(100, int(value)))
        self.metric_labels[key].setText(
            f"{percentage}%"
        )
        self.metric_bars[key].setValue(percentage)


class AstraOSWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "AstraOS | Intelligent Productivity"
        )
        self.resize(1440, 900)
        self.setMinimumSize(1050, 700)

        self.navigation_buttons = []
        self.pages = QStackedWidget()

        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.create_sidebar(main_layout)
        self.create_content(main_layout)

        saved_theme = get_setting("theme", "dark")
        self.apply_theme(saved_theme if saved_theme in ("dark", "light") else "dark")
        self.theme_selector.setCurrentIndex(1 if saved_theme == "light" else 0)

        logger.info("AstraOS dashboard initialized")

    def create_sidebar(self, parent_layout):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(255)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(15, 20, 15, 15)

        brand = QLabel("✦ AstraOS")
        brand.setObjectName("brand")
        layout.addWidget(brand)

        subtitle = QLabel("INTELLIGENT WORKSPACE")
        subtitle.setObjectName("muted")
        layout.addWidget(subtitle)

        layout.addSpacing(30)

        items = [
            "◈   Dashboard",
            "✦   AI Assistant",
            "▣   File Manager",
            "✓   Task Manager",
            "▤   App Launcher",
            "◉   System Monitor",
            "⚡  Automation",
            "⚙   Settings",
        ]

        for index, title in enumerate(items):
            button = QPushButton(title)
            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )
            button.clicked.connect(
                lambda checked=False, i=index: self.navigate(i)
            )
            self.navigation_buttons.append(button)
            layout.addWidget(button)

        layout.addStretch()

        footer = QLabel("AstraOS  •  Version 1.0.0")
        footer.setObjectName("muted")
        layout.addWidget(footer)

        parent_layout.addWidget(sidebar)

    def create_content(self, parent_layout):
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)

        topbar = QHBoxLayout()

        self.page_title = QLabel("Dashboard")
        self.page_title.setStyleSheet(
            "font-size: 25px; font-weight: bold;"
        )
        topbar.addWidget(self.page_title)
        topbar.addStretch()

        self.theme_selector = QComboBox()
        self.theme_selector.addItems(
            ["Dark Theme", "Light Theme"]
        )
        self.theme_selector.currentIndexChanged.connect(
            lambda index: self.apply_theme(
                "dark" if index == 0 else "light"
            )
        )

        topbar.addWidget(self.theme_selector)
        layout.addLayout(topbar)

        self.pages.addWidget(
            DashboardWidget(self.navigate)
        )

        self.page_names = [
            "Dashboard",
            "AI Assistant",
            "File Manager",
            "Task Manager",
            "App Launcher",
            "System Monitor",
            "Automation",
            "Settings",
        ]

        page_widgets = [
            AssistantWidget(),
            FileManagerWidget(),
            TaskManagerWidget(),
            AppLauncherWidget(),
            AdvancedSystemMonitorWidget(),
            AutomationWidget(),
            self.create_settings_page(),
        ]
        for page_widget in page_widgets:
            self.pages.addWidget(page_widget)

        layout.addWidget(self.pages)
        parent_layout.addWidget(content)

        self.navigate(0)

    def create_settings_page(self):
        page = SettingsWidget()
        page.theme_changed.connect(self.apply_theme)
        return page

    def create_placeholder(self, name):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel(name)
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold;"
        )

        description = QLabel(
            "This module will be developed in its roadmap phase."
        )
        description.setObjectName("muted")

        layout.addWidget(title)
        layout.addWidget(description)

        return page

    def navigate(self, index):
        if not 0 <= index < self.pages.count():
            return

        self.pages.setCurrentIndex(index)
        self.page_title.setText(self.page_names[index])

        for button_index, button in enumerate(
            self.navigation_buttons
        ):
            button.setObjectName(
                "active" if button_index == index else ""
            )
            button.style().unpolish(button)
            button.style().polish(button)

    def apply_theme(self, theme):
        if theme not in ("dark", "light"):
            theme = "dark"
        set_setting("theme", theme)
        if hasattr(self, "theme_selector"):
            target = 1 if theme == "light" else 0
            if self.theme_selector.currentIndex() != target:
                self.theme_selector.blockSignals(True)
                self.theme_selector.setCurrentIndex(target)
                self.theme_selector.blockSignals(False)
        self.setStyleSheet(
            DARK_STYLE if theme == "dark" else LIGHT_STYLE
        )
        if hasattr(self, "pages") and self.pages.count() > 7:
            settings_page = self.pages.widget(7)
            if hasattr(settings_page, "set_theme"):
                settings_page.set_theme(theme)

