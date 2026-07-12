"""Qoma OS — Browser Page.

Connects to the existing BrowserActions module.
Provides URL navigation, Google/YouTube search, and page info.
"""

from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QTextEdit, QGroupBox,
    QSizePolicy,
)


class _BrowserWorker(QThread):
    """Background thread for browser operations (playwright is blocking)."""

    finished = Signal(str, str)  # (operation, result)
    error = Signal(str, str)  # (operation, error)

    def __init__(self, action_fn, op_name):
        super().__init__()
        self._action = action_fn
        self._op_name = op_name

    def run(self):
        try:
            result = self._action()
            self.finished.emit(self._op_name, str(result))
        except Exception as e:
            self.error.emit(self._op_name, str(e))


class BrowserPage(QWidget):
    """Browser control page connected to existing BrowserActions."""

    status_update = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._browser_actions = None
        self._browser_open = False
        self._worker = None

        self._build_ui()

    def _ensure_browser(self):
        """Lazy-initialize BrowserActions on first use."""
        if self._browser_actions is None:
            from browser.actions import BrowserActions
            self._browser_actions = BrowserActions()
        return self._browser_actions

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QLabel("Browser")
        header.setObjectName("pageHeader")
        layout.addWidget(header)

        sub = QLabel("Control the browser using Playwright automation")
        sub.setObjectName("pageSubheader")
        layout.addWidget(sub)

        # ── URL Bar ─────────────────────────────────
        url_row = QWidget()
        url_row.setStyleSheet("background: transparent;")
        url_layout = QHBoxLayout(url_row)
        url_layout.setContentsMargins(24, 8, 24, 8)
        url_layout.setSpacing(8)

        self._url_input = QLineEdit()
        self._url_input.setObjectName("browserUrlBar")
        self._url_input.setPlaceholderText("Enter URL (e.g. https://google.com)")
        self._url_input.returnPressed.connect(self._open_url)
        url_layout.addWidget(self._url_input, 1)

        go_btn = QPushButton("Go")
        go_btn.setObjectName("browserNavBtn")
        go_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        go_btn.clicked.connect(self._open_url)
        url_layout.addWidget(go_btn)

        layout.addWidget(url_row)

        # ── Quick Actions ───────────────────────────
        actions_row = QWidget()
        actions_row.setStyleSheet("background: transparent;")
        act_layout = QHBoxLayout(actions_row)
        act_layout.setContentsMargins(24, 0, 24, 8)
        act_layout.setSpacing(8)

        self._google_input = QLineEdit()
        self._google_input.setObjectName("browserUrlBar")
        self._google_input.setPlaceholderText("Search Google...")
        self._google_input.returnPressed.connect(self._search_google)
        act_layout.addWidget(self._google_input, 1)

        google_btn = QPushButton("Google")
        google_btn.setObjectName("browserNavBtn")
        google_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        google_btn.clicked.connect(self._search_google)
        act_layout.addWidget(google_btn)

        yt_btn = QPushButton("YouTube")
        yt_btn.setObjectName("browserNavBtn")
        yt_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        yt_btn.clicked.connect(self._search_youtube)
        act_layout.addWidget(yt_btn)

        layout.addWidget(actions_row)

        # ── Control Buttons ─────────────────────────
        ctrl_row = QWidget()
        ctrl_row.setStyleSheet("background: transparent;")
        ctrl_layout = QHBoxLayout(ctrl_row)
        ctrl_layout.setContentsMargins(24, 0, 24, 8)
        ctrl_layout.setSpacing(8)

        self._screenshot_btn = QPushButton("Screenshot")
        self._screenshot_btn.setObjectName("browserNavBtn")
        self._screenshot_btn.clicked.connect(self._take_screenshot)
        ctrl_layout.addWidget(self._screenshot_btn)

        self._get_text_btn = QPushButton("Get Page Text")
        self._get_text_btn.setObjectName("browserNavBtn")
        self._get_text_btn.clicked.connect(self._get_text)
        ctrl_layout.addWidget(self._get_text_btn)

        self._get_html_btn = QPushButton("Get HTML")
        self._get_html_btn.setObjectName("browserNavBtn")
        self._get_html_btn.clicked.connect(self._get_html)
        ctrl_layout.addWidget(self._get_html_btn)

        ctrl_layout.addStretch()

        self._close_btn = QPushButton("Close Browser")
        self._close_btn.setObjectName("browserNavBtn")
        self._close_btn.clicked.connect(self._close_browser)
        ctrl_layout.addWidget(self._close_btn)

        layout.addWidget(ctrl_row)

        # ── Info Labels ─────────────────────────────
        info_group = QGroupBox("Page Info")
        info_group.setObjectName("settingsGroup")
        info_layout = QVBoxLayout(info_group)
        info_layout.setContentsMargins(14, 20, 14, 14)

        self._title_label = QLabel("Title: -")
        self._title_label.setObjectName("settingLabel")
        info_layout.addWidget(self._title_label)

        self._url_label = QLabel("URL: -")
        self._url_label.setObjectName("settingLabel")
        self._url_label.setWordWrap(True)
        info_layout.addWidget(self._url_label)

        layout.addWidget(info_group, alignment=Qt.AlignmentFlag.AlignLeft)

        # ── Output Console ──────────────────────────
        self._output = QTextEdit()
        self._output.setReadOnly(True)
        self._output.setPlaceholderText("Browser output will appear here...")
        self._output.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self._output, 1)

    # ── Browser Operations ───────────────────────────

    def _run_browser_op(self, op_name, fn):
        if self._worker and self._worker.isRunning():
            self._append_output(f"[Busy] Wait for current operation to finish.")
            return
        self._append_output(f"[{op_name}] Starting...")
        self._worker = _BrowserWorker(fn, op_name)
        self._worker.finished.connect(self._on_browser_result)
        self._worker.error.connect(self._on_browser_error)
        self._worker.start()

    def _open_url(self):
        url = self._url_input.text().strip()
        if not url:
            return
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        self._url_input.setText(url)
        self._run_browser_op("Open URL", lambda: self._ensure_browser().open_website(url))

    def _search_google(self):
        query = self._google_input.text().strip()
        if not query:
            return
        self._run_browser_op("Google Search", lambda: self._ensure_browser().search_google(query))

    def _search_youtube(self):
        query = self._google_input.text().strip()
        if not query:
            return
        self._run_browser_op("YouTube Search", lambda: self._ensure_browser().search_youtube(query))

    def _take_screenshot(self):
        self._run_browser_op("Screenshot", lambda: self._ensure_browser().screenshot())

    def _get_text(self):
        self._run_browser_op("Get Text", lambda: self._ensure_browser().get_page_text())

    def _get_html(self):
        self._run_browser_op("Get HTML", lambda: self._ensure_browser().get_page_html())

    def _close_browser(self):
        try:
            if self._browser_actions:
                self._browser_actions.close_browser()
                self._browser_actions = None
            self._append_output("[Browser] Closed.")
            self._title_label.setText("Title: -")
            self._url_label.setText("URL: -")
        except Exception as e:
            self._append_output(f"[Error] {e}")

    def close_browser(self):
        """Called from main window on close."""
        try:
            if self._browser_actions:
                self._browser_actions.close_browser()
        except Exception:
            pass

    # ── Slots ────────────────────────────────────────

    def _on_browser_result(self, op, result):
        self._append_output(f"[{op}] {result}")
        # Update info if possible
        try:
            ba = self._ensure_browser()
            self._title_label.setText(f"Title: {ba.get_title()}")
            self._url_label.setText(f"URL: {ba.get_url()}")
        except Exception:
            pass

    def _on_browser_error(self, op, error):
        self._append_output(f"[{op} Error] {error}")

    def _append_output(self, text):
        from datetime import datetime
        time_str = datetime.now().strftime("%H:%M:%S")
        self._output.append(f'<span style="color:#5a5a7a;">[{time_str}]</span> {text}')