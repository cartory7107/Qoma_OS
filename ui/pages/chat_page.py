"""Qoma OS — Chat Page.

Connects to the existing Brain.think() API.
Runs brain.think() on a background thread to keep UI responsive.
"""

import uuid
import threading
from datetime import datetime

from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QScrollArea,
    QTextEdit, QPushButton, QLabel, QFrame, QSizePolicy,
)


class _ThinkWorker(QThread):
    """Background thread for brain.think()."""

    finished = Signal(str, str)  # (msg_id, response_text)
    error = Signal(str, str)  # (msg_id, error_text)

    def __init__(self, brain, prompt, msg_id):
        super().__init__()
        self.brain = brain
        self.prompt = prompt
        self.msg_id = msg_id

    def run(self):
        try:
            response = self.brain.think(self.prompt)
            self.finished.emit(self.msg_id, response)
        except Exception as e:
            self.error.emit(self.msg_id, str(e))


class ChatPage(QWidget):
    """Chat interface connected to Brain.think()."""

    response_ready = Signal(str)
    status_update = Signal(str)

    def __init__(self, brain, tool_executor, parent=None):
        super().__init__(parent)
        self.brain = brain
        self.tool_executor = tool_executor
        self._messages = []  # list of (role, text, time_str)
        self._worker = None

        self._build_ui()
        self._append_system_message(
            f"Welcome to Qoma OS. {self.tool_executor.count()} tools available. Type a message to begin."
        )

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Page header
        header = QLabel("Chat")
        header.setObjectName("pageHeader")
        layout.addWidget(header)

        sub = QLabel("Interact with Qoma OS using natural language")
        sub.setObjectName("pageSubheader")
        layout.addWidget(sub)

        # Messages area (scrollable)
        self._scroll = QScrollArea()
        self._scroll.setObjectName("chatMessages")
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._msg_container = QWidget()
        self._msg_layout = QVBoxLayout(self._msg_container)
        self._msg_layout.setContentsMargins(20, 12, 20, 12)
        self._msg_layout.setSpacing(10)
        self._msg_layout.addStretch()

        self._scroll.setWidget(self._msg_container)
        layout.addWidget(self._scroll, 1)

        # Input area
        input_bar = QWidget()
        input_bar.setStyleSheet("background: transparent;")
        input_layout = QHBoxLayout(input_bar)
        input_layout.setContentsMargins(20, 12, 20, 16)
        input_layout.setSpacing(10)

        self._input = QTextEdit()
        self._input.setObjectName("chatInput")
        self._input.setPlaceholderText("Message Qoma OS...")
        self._input.setFixedHeight(48)
        self._input.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self._input.installEventFilter(self)
        input_layout.addWidget(self._input, 1)

        self._send_btn = QPushButton("Send")
        self._send_btn.setObjectName("sendBtn")
        self._send_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._send_btn.clicked.connect(self._on_send)
        input_layout.addWidget(self._send_btn)

        layout.addWidget(input_bar)

    # ── Event Filter ─────────────────────────────────

    def eventFilter(self, obj, event):
        if obj is self._input and event.type() == event.Type.KeyPress:
            if (
                event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
                and not event.modifiers() & Qt.KeyboardModifier.ShiftModifier
            ):
                self._on_send()
                return True
        return super().eventFilter(obj, event)

    # ── Send Logic ───────────────────────────────────

    def _on_send(self):
        text = self._input.toPlainText().strip()
        if not text or self._worker is not None:
            return

        self._input.clear()
        msg_id = str(uuid.uuid4())[:8]

        # Show user message immediately
        self._append_user_message(text)
        self.status_update.emit("Thinking...")

        # Disable input
        self._send_btn.setEnabled(False)
        self._input.setEnabled(False)

        # Launch brain.think on background thread
        self._worker = _ThinkWorker(self.brain, text, msg_id)
        self._worker.finished.connect(self._on_response)
        self._worker.error.connect(self._on_error)
        self._worker.start()

    def _on_response(self, msg_id, response):
        self._append_ai_message(response)
        self._reset_input()
        self.response_ready.emit(msg_id)

    def _on_error(self, msg_id, error_text):
        self._append_ai_message(f"Error: {error_text}")
        self._reset_input()
        self.response_ready.emit(msg_id)

    def _reset_input(self):
        self._worker = None
        self._send_btn.setEnabled(True)
        self._input.setEnabled(True)
        self._input.setFocus()

    # ── Message Bubbles ──────────────────────────────

    def _append_user_message(self, text):
        time_str = datetime.now().strftime("%H:%M")
        self._messages.append(("user", text, time_str))
        self._create_bubble(text, time_str, is_user=True)

    def _append_ai_message(self, text):
        time_str = datetime.now().strftime("%H:%M")
        self._messages.append(("ai", text, time_str))
        self._create_bubble(text, time_str, is_user=False)

    def _append_system_message(self, text):
        time_str = datetime.now().strftime("%H:%M")
        self._messages.append(("system", text, time_str))
        self._create_bubble(text, time_str, is_user=None)

    def _create_bubble(self, text, time_str, is_user):
        bubble = QFrame()
        bubble.setObjectName("userBubble" if is_user else "aiBubble")

        blayout = QVBoxLayout(bubble)
        blayout.setContentsMargins(12, 8, 12, 6)
        blayout.setSpacing(4)

        msg = QLabel(text)
        msg.setObjectName("msgLabel")
        msg.setWordWrap(True)
        msg.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        blayout.addWidget(msg)

        time_label = QLabel(time_str)
        time_label.setObjectName("msgTime")
        if is_user:
            time_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        blayout.addWidget(time_label)

        # Insert before stretch
        idx = self._msg_layout.count() - 1
        self._msg_layout.insertWidget(idx, bubble)

        if is_user:
            row = QHBoxLayout()
            row.addStretch()
            row.addWidget(bubble)
            wrapper = QWidget()
            wrapper.setLayout(row)
            self._msg_layout.insertWidget(idx, wrapper)
            bubble.setParent(wrapper)
            self._msg_layout.takeAt(idx + 1)  # remove standalone bubble

        # Auto-scroll
        QTimer = __import__("PySide6.QtCore", fromlist=["QTimer"]).QTimer
        QTimer.singleShot(50, self._scroll_to_bottom)

    def _scroll_to_bottom(self):
        sb = self._scroll.verticalScrollBar()
        sb.setValue(sb.maximum())

    # ── Public API ───────────────────────────────────

    def clear_messages(self):
        """Remove all message widgets."""
        while self._msg_layout.count():
            item = self._msg_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        self._msg_layout.addStretch()
        self._messages.clear()