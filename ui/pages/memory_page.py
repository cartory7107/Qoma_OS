"""Qoma OS — Memory Page.

Displays stored conversations, working memory, long-term memory,
and user preferences from the existing Memory module.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QScrollArea, QFrame, QPushButton, QTextEdit,
    QTabWidget, QSizePolicy,
)


class MemoryPage(QWidget):
    """Memory viewer connected to the existing Memory module."""

    def __init__(self, memory, parent=None):
        super().__init__(parent)
        self.memory = memory
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QLabel("Memory")
        header.setObjectName("pageHeader")
        layout.addWidget(header)

        sub = QLabel("View stored conversations, facts, and preferences")
        sub.setObjectName("pageSubheader")
        layout.addWidget(sub)

        # ── Tab buttons ─────────────────────────────
        tab_row = QWidget()
        tab_row.setStyleSheet("background: transparent;")
        tab_layout = QHBoxLayout(tab_row)
        tab_layout.setContentsMargins(24, 4, 24, 8)
        tab_layout.setSpacing(4)

        self._tabs = QTabWidget()
        self._tabs.setDocumentMode(True)

        # Tab 1: Conversation
        conv_tab = QWidget()
        conv_layout = QVBoxLayout(conv_tab)
        conv_layout.setContentsMargins(0, 8, 0, 0)
        self._conv_scroll = QScrollArea()
        self._conv_scroll.setWidgetResizable(True)
        self._conv_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._conv_container = QWidget()
        self._conv_layout = QVBoxLayout(self._conv_container)
        self._conv_layout.setContentsMargins(20, 8, 20, 8)
        self._conv_layout.setSpacing(8)
        self._conv_layout.addStretch()
        self._conv_scroll.setWidget(self._conv_container)
        conv_layout.addWidget(self._conv_scroll, 1)

        # Clear button
        clear_btn = QPushButton("Clear Conversation")
        clear_btn.setObjectName("sendBtn")
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.clicked.connect(self._clear_conversation)
        conv_layout.addWidget(clear_btn, alignment=Qt.AlignmentFlag.AlignRight)

        self._tabs.addTab(conv_tab, "Conversation")

        # Tab 2: Working Memory
        work_tab = QWidget()
        work_layout = QVBoxLayout(work_tab)
        work_layout.setContentsMargins(20, 8, 20, 8)
        self._work_text = QTextEdit()
        self._work_text.setReadOnly(True)
        self._work_text.setPlaceholderText("No working memory stored.")
        work_layout.addWidget(self._work_text)
        self._tabs.addTab(work_tab, "Working")

        # Tab 3: Long-Term Memory
        long_tab = QWidget()
        long_layout = QVBoxLayout(long_tab)
        long_layout.setContentsMargins(20, 8, 20, 8)
        self._long_text = QTextEdit()
        self._long_text.setReadOnly(True)
        self._long_text.setPlaceholderText("No long-term memories stored.")
        long_layout.addWidget(self._long_text)
        self._tabs.addTab(long_tab, "Long-Term")

        # Tab 4: Preferences
        pref_tab = QWidget()
        pref_layout = QVBoxLayout(pref_tab)
        pref_layout.setContentsMargins(20, 8, 20, 8)
        self._pref_text = QTextEdit()
        self._pref_text.setReadOnly(True)
        self._pref_text.setPlaceholderText("No preferences set.")
        pref_layout.addWidget(self._pref_text)
        self._tabs.addTab(pref_tab, "Preferences")

        layout.addWidget(self._tabs, 1)

        # Stats bar
        self._stats_label = QLabel("")
        self._stats_label.setObjectName("settingLabel")
        self._stats_label.setStyleSheet("padding: 8px 24px;")
        layout.addWidget(self._stats_label)

        self._tabs.currentChanged.connect(self._on_tab_changed)

    # ── Refresh ──────────────────────────────────────

    def refresh(self):
        self._load_conversation()
        self._load_working_memory()
        self._load_long_term_memory()
        self._load_preferences()
        self._update_stats()

    def _load_conversation(self):
        # Clear existing
        while self._conv_layout.count():
            item = self._conv_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        self._conv_layout.addStretch()

        try:
            messages = self.memory.get_messages()
        except Exception:
            messages = []

        if not messages:
            empty = QLabel("No conversation history.")
            empty.setStyleSheet("color: #5a5a7a; padding: 20px;")
            self._conv_layout.insertWidget(0, empty)
            return

        for msg in reversed(messages):
            role = msg.get("role", "unknown")
            content = msg.get("content", "")

            card = QFrame()
            card.setObjectName("memoryCard")

            clayout = QVBoxLayout(card)
            clayout.setContentsMargins(12, 8, 12, 8)
            clayout.setSpacing(4)

            role_label = QLabel(role.upper())
            role_label.setObjectName("memoryTitle")
            role_colors = {"user": "#7b7bff", "assistant": "#4ade80", "system": "#f59e0b"}
            role_label.setStyleSheet(
                f"color: {role_colors.get(role, '#a0a0b8')}; font-size: 11px; font-weight: 700;"
            )
            clayout.addWidget(role_label)

            text_label = QLabel(content[:500])
            text_label.setObjectName("memoryText")
            text_label.setWordWrap(True)
            if len(content) > 500:
                text_label.setText(content[:500] + "...")
            clayout.addWidget(text_label)

            idx = self._conv_layout.count() - 1
            self._conv_layout.insertWidget(idx, card)

    def _load_working_memory(self):
        try:
            data = self.memory.get_all_working()
            if data:
                text = "\n".join(f"  {k}: {v}" for k, v in data.items())
                self._work_text.setPlainText(text or "Empty.")
            else:
                self._work_text.setPlainText("")
        except Exception:
            self._work_text.setPlainText("Could not load working memory.")

    def _load_long_term_memory(self):
        try:
            data = self.memory.get_all_long_term()
            if data:
                text = "\n".join(f"  {k}: {v}" for k, v in data.items())
                self._long_text.setPlainText(text or "Empty.")
            else:
                self._long_text.setPlainText("")
        except Exception:
            self._long_text.setPlainText("Could not load long-term memory.")

    def _load_preferences(self):
        try:
            data = self.memory.get_all_preferences()
            if data:
                text = "\n".join(f"  {k}: {v}" for k, v in data.items())
                self._pref_text.setPlainText(text or "Empty.")
            else:
                self._pref_text.setPlainText("")
        except Exception:
            self._pref_text.setPlainText("Could not load preferences.")

    def _update_stats(self):
        try:
            count = self.memory.get_messages().__len__() if self.memory.get_messages() else 0
            self._stats_label.setText(f"  Messages: {count}")
        except Exception:
            self._stats_label.setText("")

    def _on_tab_changed(self, index):
        pass  # Data is loaded on refresh()

    def _clear_conversation(self):
        self.memory.clear()
        self.refresh()