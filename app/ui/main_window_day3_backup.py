from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget,
    QGridLayout, QComboBox
)

DARK_STYLE = """
QMainWindow, QWidget#central { background:#10131c; color:#f4f5f8; font-family:'Segoe UI'; }
QFrame#sidebar { background:#171b27; border-right:1px solid #292e3d; }
QLabel { color:#f4f5f8; }
QLabel#muted { color:#969db0; }
QLabel#brand { font-size:23px; font-weight:bold; color:#9a8cff; padding:12px; }
QPushButton { background:transparent; color:#c4c9d6; border:0; border-radius:9px; padding:12px; text-align:left; font-size:14px; }
QPushButton:hover { background:#292e40; color:white; }
QPushButton#active { background:#343052; color:#b8adff; font-weight:bold; }
QFrame#card { background:#1a2030; border:1px solid #2b3347; border-radius:14px; }
QComboBox { background:#252b3b; color:white; border:1px solid #394157; padding:8px; border-radius:7px; }
"""

LIGHT_STYLE = """
QMainWindow, QWidget#central { background:#f4f6fb; color:#202638; font-family:'Segoe UI'; }
QFrame#sidebar { background:white; border-right:1px solid #e2e6ef; }
QLabel { color:#202638; }
QLabel#muted { color:#69748a; }
QLabel#brand { font-size:23px; font-weight:bold; color:#6252c8; padding:12px; }
QPushButton { background:transparent; color:#46516a; border:0; border-radius:9px; padding:12px; text-align:left; font-size:14px; }
QPushButton:hover { background:#edf0fa; }
QPushButton#active { background:#e8e4ff; color:#5544b8; font-weight:bold; }
QFrame#card { background:white; border:1px solid #e4e8f0; border-radius:14px; }
QComboBox { background:white; color:#202638; border:1px solid #d9deea; padding:8px; border-radius:7px; }
"""


class AstraOSWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AstraOS | Intelligent Productivity")
        self.resize(1250, 780)
        self.setMinimumSize(950, 600)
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
            "⌂   Dashboard", "✧   AI Assistant", "▣   File Manager",
            "✓   Task Manager", "▤   App Launcher", "◉   System Monitor",
            "⚙   Automation", "⚙   Settings"
        ]
        for index, title in enumerate(items):
            button = QPushButton(title)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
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
        self.page_title.setStyleSheet("font-size:25px;font-weight:bold;")
        topbar.addWidget(self.page_title)
        topbar.addStretch()

        self.theme_selector = QComboBox()
        self.theme_selector.addItems(["Dark Theme", "Light Theme"])
        self.theme_selector.currentIndexChanged.connect(
            lambda index: self.apply_theme("dark" if index == 0 else "light")
        )
        topbar.addWidget(self.theme_selector)
        layout.addLayout(topbar)

        self.pages.addWidget(self.create_dashboard())
        for name in [
            "AI Assistant", "File Manager", "Task Manager",
            "App Launcher", "System Monitor", "Automation", "Settings"
        ]:
            self.pages.addWidget(self.create_placeholder(name))

        layout.addWidget(self.pages)
        parent_layout.addWidget(content)
        self.navigate(0)

    def create_dashboard(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(20)

        welcome = QLabel("Welcome to AstraOS")
        welcome.setStyleSheet("font-size:27px;font-weight:bold;")
        layout.addWidget(welcome)

        description = QLabel(
            "Your intelligent workspace. Everything in one place."
        )
        description.setObjectName("muted")
        layout.addWidget(description)

        grid = QGridLayout()
        grid.setSpacing(16)
        cards = [
            ("AI ASSISTANT", "Ready to help", "Your productivity companion"),
            ("TASK MANAGER", "Manage tasks", "Organize your work"),
            ("FILE MANAGER", "Explore files", "Keep files organized"),
            ("SYSTEM MONITOR", "System overview", "Monitor your device")
        ]
        for index, (title, value, detail) in enumerate(cards):
            grid.addWidget(
                self.create_card(title, value, detail),
                index // 2, index % 2
            )
        layout.addLayout(grid)

        activity_title = QLabel("Recent Activity")
        activity_title.setStyleSheet("font-size:19px;font-weight:bold;")
        layout.addWidget(activity_title)
        layout.addWidget(self.create_card(
            "SYSTEM STATUS", "AstraOS UI initialized",
            "Your workspace is ready."
        ))
        layout.addStretch()
        return page

    def create_card(self, title, value, detail):
        card = QFrame()
        card.setObjectName("card")
        card.setMinimumHeight(125)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)

        heading = QLabel(title)
        heading.setObjectName("muted")
        heading.setStyleSheet("font-size:11px;font-weight:bold;")
        main = QLabel(value)
        main.setStyleSheet("font-size:20px;font-weight:bold;")
        description = QLabel(detail)
        description.setObjectName("muted")

        layout.addWidget(heading)
        layout.addWidget(main)
        layout.addWidget(description)
        return card

    def create_placeholder(self, name):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title = QLabel(name)
        title.setStyleSheet("font-size:28px;font-weight:bold;")
        description = QLabel(
            "This module will be integrated in upcoming development days."
        )
        description.setObjectName("muted")
        layout.addWidget(title)
        layout.addWidget(description)
        return page

    def navigate(self, index):
        self.pages.setCurrentIndex(index)
        self.page_title.setText(
            "Dashboard" if index == 0
            else self.navigation_buttons[index].text().strip()
        )
        for i, button in enumerate(self.navigation_buttons):
            button.setObjectName("active" if i == index else "")
            button.style().unpolish(button)
            button.style().polish(button)

    def apply_theme(self, theme):
        self.setStyleSheet(
            DARK_STYLE if theme == "dark" else LIGHT_STYLE
        )
