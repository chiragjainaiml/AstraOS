from html import escape
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QLineEdit, QPushButton, QMessageBox
)
from app.modules.assistant.service import (
    send_message, get_chat_history, clear_chat_history, get_ai_status
)

class AssistantWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(10)
        title = QLabel("AstraOS AI Assistant")
        title.setStyleSheet("font-size:25px;font-weight:700;")
        root.addWidget(title)
        status = get_ai_status()
        mode = "Online provider configured" if status["online_configured"] else "Offline mode · Add an API key through your environment to enable online AI"
        self.note = QLabel(mode)
        self.note.setObjectName("muted")
        self.note.setWordWrap(True)
        root.addWidget(self.note)
        # Keep the message composer above the transcript so it remains visible
        # even on shorter laptop displays and smaller window sizes.
        row = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setMinimumHeight(42)
        self.input.setPlaceholderText("Ask about Python, tasks, files, or AstraOS…")
        self.input.returnPressed.connect(self.send)
        send_button = QPushButton("Send")
        send_button.setMinimumHeight(42)
        send_button.setMinimumWidth(82)
        send_button.clicked.connect(self.send)
        clear_button = QPushButton("Clear history")
        clear_button.setMinimumHeight(42)
        clear_button.clicked.connect(self.clear)
        row.addWidget(self.input, 1)
        row.addWidget(send_button)
        row.addWidget(clear_button)
        root.addLayout(row)

        self.chat = QTextEdit()
        self.chat.setReadOnly(True)
        self.chat.setMinimumHeight(180)
        self.chat.setPlaceholderText("Your conversation will appear here…")
        root.addWidget(self.chat, 1)
        self.load_history()

    def load_history(self):
        self.chat.clear()
        for item in get_chat_history():
            who = "You" if item["role"] == "user" else "AstraOS"
            safe_message = escape(str(item["message"])).replace("\n", "<br>")
            self.chat.append(f"<b>{who}:</b> {safe_message}")

    def send(self):
        message = self.input.text().strip()
        if not message:
            return
        self.input.setEnabled(False)
        try:
            send_message(message)
            self.input.clear()
            self.load_history()
        except Exception as exc:
            QMessageBox.warning(self, "Assistant error", str(exc))
        finally:
            self.input.setEnabled(True)
            self.input.setFocus()

    def clear(self):
        answer = QMessageBox.question(
            self, "Clear chat history", "Delete the locally saved assistant chat history?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            clear_chat_history()
            self.chat.clear()
