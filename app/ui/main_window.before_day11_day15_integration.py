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
from app.modules.file_manager.widget import FileManagerWidget
from app.modules.task_manager.widget import TaskManagerWidget
from app.modules.app_launcher.widget import AppLauncherWidget
from app.modules.system_monitor.widget import SystemMonitorWidget


logger = get_logger("AstraOS.UI")


DARK_STYLE = """
QMainWindow, QWidget#central {
    background: #10131c;
    color: #f4f5f8;
    font-family: 'Segoe UI';
}
QFrame#sidebar {
    background: #171b27;
    border-right: 1px solid #292e3d;
}
QLabel { color: #f4f5f8; }
QLabel#muted { color: #969db0; }
QLabel#brand {
    font-size: 23px;
    font-weight: bold;
    color: #9a8cff;
    padding: 12px;
}
QPushButton {
    background: transparent;
    color: #c4c9d6;
    border: none;
    border-radius: 9px;
    padding: 12px;
    text-align: left;
    font-size: 14px;
}
QPushButton:hover { background: #292e40; color: white; }
QPushButton#active {
    background: #343052;
    color: #b8adff;
    font-weight: bold;
}
QPushButton#quick {
    background: #292e40;
    border-radius: 9px;
    padding: 12px;
}
QPushButton#quick:hover { background: #454064; }
QFrame#card {
    background: #1a2030;
    border: 1px solid #2b3347;
    border-radius: 14px;
}
QProgressBar {
    background: #30374a;
    border: none;
    border-radius: 5px;
    height: 9px;
    text-align: center;
}
QProgressBar::chunk {
    background: #9282ff;
    border-radius: 5px;
}
QComboBox {
    background: #252b3b;
    color: white;
    border: 1px solid #394157;
    padding: 8px;
    border-radius: 7px;
}
"""

LIGHT_STYLE = """
QMainWindow, QWidget#central {
    background: #f4f6fb;
    color: #202638;
    font-family: 'Segoe UI';
}
QFrame#sidebar {
    background: white;
    border-right: 1px solid #e2e6ef;
}
QLabel { color: #202638; }
QLabel#muted { color: #69748a; }
QLabel#brand {
    font-size: 23px;
    font-weight: bold;
    color: #6252c8;
    padding: 12px;
}
QPushButton {
    background: transparent;
    color: #46516a;
    border: none;
    border-radius: 9px;
    padding: 12px;
    text-align: left;
    font-size: 14px;
}
QPushButton:hover { background: #edf0fa; }
QPushButton#active {
    background: #e8e4ff;
    color: #5544b8;
    font-weight: bold;
}
QPushButton#quick {
    background: #edf0fa;
    border-radius: 9px;
    padding: 12px;
}
QPushButton#quick:hover { background: #e1dcff; }
QFrame#card {
    background: white;
    border: 1px solid #e4e8f0;
    border-radius: 14px;
}
QProgressBar {
    background: #e7eaf2;
    border: none;
    border-radius: 5px;
    height: 9px;
}
QProgressBar::chunk {
    background: #7563d8;
    border-radius: 5px;
}
QComboBox {
    background: white;
    color: #202638;
    border: 1px solid #d9deea;
    padding: 8px;
    border-radius: 7px;
}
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
        layout.setSpacing(18)
        layout.setContentsMargins(2, 4, 2, 4)

        heading = QLabel("Welcome to AstraOS")
        heading.setStyleSheet(
            "font-size: 27px; font-weight: bold;"
        )
        layout.addWidget(heading)

        subtitle = QLabel(
            "Your intelligent workspace. Everything in one place."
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
        card.setMinimumHeight(130)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 13, 16, 13)

        title_label = QLabel(title)
        title_label.setObjectName("muted")
        title_label.setStyleSheet(
            "font-size: 11px; font-weight: bold;"
        )

        value_label = QLabel("Loading...")
        value_label.setStyleSheet(
            "font-size: 22px; font-weight: bold;"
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
        self.resize(1250, 800)
        self.setMinimumSize(950, 650)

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

        self.apply_theme("dark")

        logger.info("AstraOS dashboard initialized")

    def create_sidebar(self, parent_layout):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(235)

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
            "⌂   Dashboard",
            "✧   AI Assistant",
            "▣   File Manager",
            "✓   Task Manager",
            "▤   App Launcher",
            "◉   System Monitor",
            "⚙   Automation",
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
        layout.setContentsMargins(28, 24, 28, 24)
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
            self.create_placeholder("AI Assistant"),
            FileManagerWidget(),
            TaskManagerWidget(),
            AppLauncherWidget(),
            SystemMonitorWidget(),
            self.create_placeholder("Automation"),
            self.create_placeholder("Settings"),
        ]
        for page_widget in page_widgets:
            self.pages.addWidget(page_widget)

        layout.addWidget(self.pages)
        parent_layout.addWidget(content)

        self.navigate(0)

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
        self.setStyleSheet(
            DARK_STYLE if theme == "dark" else LIGHT_STYLE
        )

