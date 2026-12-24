import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

import pytest
from PySide6.QtWidgets import QApplication, QLineEdit, QPushButton, QTextEdit
from app.modules.assistant.widget import AssistantWidget
from app.ui.main_window import AstraOSWindow

@pytest.fixture(scope='module')
def qt_app():
    app = QApplication.instance() or QApplication([])
    yield app

def test_assistant_composer_is_visible_and_usable(qt_app):
    widget = AssistantWidget()
    assert isinstance(widget.input, QLineEdit)
    assert widget.input.minimumHeight() >= 40
    assert isinstance(widget.chat, QTextEdit)
    buttons = widget.findChildren(QPushButton)
    assert any(button.text() == 'Send' for button in buttons)
    assert any(button.text() == 'Clear history' for button in buttons)
    widget.close()

def test_dashboard_metric_cards_have_non_overlapping_grid_positions(qt_app):
    window = AstraOSWindow()
    dashboard = window.pages.widget(0)
    # Four cards are laid out in two rows and two columns.
    positions = [dashboard.layout().itemAt(3).layout().getItemPosition(i)[:2] for i in range(4)]
    assert positions == [(0, 0), (0, 1), (1, 0), (1, 1)]
    assert len({(r, c) for r, c in positions}) == 4
    window.close()
