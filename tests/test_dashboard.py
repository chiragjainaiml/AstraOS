import os

os.environ["QT_QPA_PLATFORM"] = "offscreen"

import pytest

from PySide6.QtWidgets import QApplication
from app.ui.main_window import AstraOSWindow


@pytest.fixture(scope="module")
def qt_app():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


def test_dashboard_has_eight_pages(qt_app):
    window = AstraOSWindow()
    assert window.pages.count() == 8
    window.close()


def test_dashboard_has_eight_navigation_buttons(qt_app):
    window = AstraOSWindow()
    assert len(window.navigation_buttons) == 8
    window.close()


def test_dashboard_has_system_metrics(qt_app):
    window = AstraOSWindow()
    dashboard = window.pages.widget(0)

    assert {"cpu", "memory", "disk", "battery"}.issubset(
        dashboard.metric_labels.keys()
    )
    window.close()


def test_navigation_changes_page(qt_app):
    window = AstraOSWindow()
    window.navigate(3)

    assert window.pages.currentIndex() == 3
    assert window.page_title.text() == "Task Manager"
    window.close()


def test_theme_switching(qt_app):
    window = AstraOSWindow()
    window.apply_theme("light")
    assert "background: #f4f6fb" in window.styleSheet()
    window.apply_theme("dark")
    assert "background: #10131c" in window.styleSheet()
    window.close()
