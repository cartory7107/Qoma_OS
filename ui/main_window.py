"""Qoma OS Desktop Application — Main Window."""

import sys
import logging
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon, QAction, QFont
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QStackedWidget, QStatusBar,
    QSizePolicy, QApplication,
)

from ui.theme import STYLESHEET
from ui.pages.chat_page import ChatPage
from ui.pages.browser_page import BrowserPage
from ui.pages.files_page import FilesPage
from ui.pages.memory_page import MemoryPage
from ui.pages.tools_page import ToolsPage
from ui.pages.settings_page import SettingsPage
from ui.splash import SplashScreen

from config.constants import APP_NAME, VERSION

logger = logging.getLogger(__name__)

# Icon chars for sidebar (no external icon files needed)
ICONS = {
    "chat": "\U0001f4ac",
    "browser": "\U0001f310",
    "files": "\U0001f4c1",
    "memory": "\U0001f9e0",
    "tools": "\U0001f527",
    "settings": "\u2699",
}

PAGE_NAMES = ["Chat", "Browser", "Files", "Memory", "Tools", "Settings"]
PAGE_KEYS = ["chat", "browser", "files", "memory", "tools", "settings"]


class MainWindow(QMainWindow):
    """Main application window for Qoma OS Desktop."""

    def __init__(self, brain, tool_executor):
        super().__init__()
        self.brain = brain
        self.tool_executor = tool_executor
        self._current_page = "chat"

        self.setWindowTitle(f"{APP_NAME} v{VERSION}")
        self.setMinimumSize(1000, 650)
        self.resize(1200, 780)

        # Restore geometry if saved
        self._restore_geometry()

        # Build UI
        self._build_ui()
        self._build_menu_bar()

        # Status bar
        self.status_bar = QStatusBar()
        self.status_bar.setObjectName("statusBar")
        self.setStatusBar(self.status_bar)
        self._update_status("Ready")

        # Connections from pages
        self.chat_page.response_ready.connect(self._on_chat_response)
        self.chat_page.status_update.connect(self._update_status)

    # ── UI Construction ──────────────────────────────

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Sidebar ────────────────────────────────
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 16, 12, 16)
        sidebar_layout.setSpacing(2)

        # Logo
        logo_label = QLabel("Qoma OS")
        logo_label.setObjectName("logoLabel")
        sidebar_layout.addWidget(logo_label)

        version_label = QLabel(f"v{VERSION}")
        version_label.setObjectName("versionLabel")
        sidebar_layout.addWidget(version_label)
        sidebar_layout.addSpacing(20)

        # Nav buttons
        self._sidebar_buttons = {}
        button_group_widget = QWidget()
        btn_layout = QVBoxLayout(button_group_widget)
        btn_layout.setContentsMargins(0, 0, 0, 0)
        btn_layout.setSpacing(2)

        for key, name in zip(PAGE_KEYS, PAGE_NAMES):
            btn = QPushButton(f"  {ICONS[key]}   {name}")
            btn.setObjectName("sidebarBtn")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            btn.clicked.connect(lambda checked, k=key: self._switch_page(k))
            btn_layout.addWidget(btn)
            self._sidebar_buttons[key] = btn

        btn_layout.addStretch()
        sidebar_layout.addWidget(button_group_widget)

        # ── Page stack ─────────────────────────────
        self.stack = QStackedWidget()
        self.chat_page = ChatPage(self.brain, self.tool_executor)
        self.browser_page = BrowserPage()
        self.files_page = FilesPage()
        self.memory_page = MemoryPage(self.brain.memory)
        self.tools_page = ToolsPage(self.tool_executor)
        self.settings_page = SettingsPage()

        self.stack.addWidget(self.chat_page)
        self.stack.addWidget(self.browser_page)
        self.stack.addWidget(self.files_page)
        self.stack.addWidget(self.memory_page)
        self.stack.addWidget(self.tools_page)
        self.stack.addWidget(self.settings_page)

        root.addWidget(sidebar)
        root.addWidget(self.stack, 1)

        # Select chat by default
        self._sidebar_buttons["chat"].setChecked(True)
        self._switch_page("chat")

    def _build_menu_bar(self):
        menu_bar = self.menuBar()
        menu_bar.setStyleSheet("background: transparent; border: none;")

        # File menu
        file_menu = menu_bar.addMenu("File")
        new_action = QAction("New Chat", self)
        new_action.setShortcut("Ctrl+N")
        new_action.triggered.connect(self._new_chat)
        file_menu.addAction(new_action)

        file_menu.addSeparator()

        quit_action = QAction("Quit", self)
        quit_action.setShortcut("Ctrl+Q")
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        # Edit menu
        edit_menu = menu_bar.addMenu("Edit")
        clear_action = QAction("Clear Conversation", self)
        clear_action.setShortcut("Ctrl+L")
        clear_action.triggered.connect(self._clear_conversation)
        edit_menu.addAction(clear_action)

        # View menu
        view_menu = menu_bar.addMenu("View")
        for key, name in zip(PAGE_KEYS, PAGE_NAMES):
            action = QAction(name, self)
            shortcut_map = {
                "chat": "Ctrl+1", "browser": "Ctrl+2", "files": "Ctrl+3",
                "memory": "Ctrl+4", "tools": "Ctrl+5", "settings": "Ctrl+6",
            }
            action.setShortcut(shortcut_map.get(key, ""))
            action.triggered.connect(lambda checked, k=key: self._switch_page(k))
            view_menu.addAction(action)

    # ── Page Switching ──────────────────────────────

    def _switch_page(self, key):
        idx = PAGE_KEYS.index(key)
        self.stack.setCurrentIndex(idx)

        # Update sidebar buttons
        for k, btn in self._sidebar_buttons.items():
            btn.setChecked(k == key)

        self._current_page = key

        # Refresh data on page switch
        if key == "memory":
            self.memory_page.refresh()
        elif key == "files":
            self.files_page.refresh()
        elif key == "tools":
            self.tools_page.refresh()

        page_label = PAGE_NAMES[idx]
        self._update_status(f"{page_label}")

    # ── Slots ───────────────────────────────────────

    def _on_chat_response(self, _msg_id):
        self._update_status("Ready")

    def _update_status(self, text):
        provider = "N/A"
        try:
            from config.settings import AI_PROVIDER, MODEL
            provider = f"{AI_PROVIDER}/{MODEL}"
        except Exception:
            pass
        self.status_bar.showMessage(f"  {text}    |    {provider}    |    Tools: {self.tool_executor.count()}")

    def _new_chat(self):
        self.brain.memory.clear()
        self.chat_page.clear_messages()
        self._switch_page("chat")

    def _clear_conversation(self):
        self.brain.memory.clear()
        self.chat_page.clear_messages()
        self._update_status("Conversation cleared")

    # ── Persistence ─────────────────────────────────

    def _restore_geometry(self):
        geo_path = Path.home() / ".qoma_os" / "window_geometry.json"
        try:
            import json
            if geo_path.exists():
                data = json.loads(geo_path.read_text())
                self.restoreGeometry(bytes.fromhex(data.get("geometry", "")))
                return
        except Exception:
            pass

    def closeEvent(self, event):
        # Save geometry
        try:
            import json
            geo_path = Path.home() / ".qoma_os"
            geo_path.mkdir(parents=True, exist_ok=True)
            data = {
                "geometry": self.saveGeometry().hex(),
            }
            (geo_path / "window_geometry.json").write_text(json.dumps(data))
        except Exception:
            pass

        # Close browser if open
        try:
            self.browser_page.close_browser()
        except Exception:
            pass

        event.accept()


# ── Application Runner ──────────────────────────────

def run_desktop():
    """Launch the Qoma OS Desktop application."""
    # Prevent Qt from eating our env vars
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(VERSION)

    # Apply dark theme
    app.setStyleSheet(STYLESHEET)

    # Set application font
    font = QFont("Inter", 10)
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    app.setFont(font)

    # ── Splash screen ───────────────────────────────
    splash = SplashScreen()
    splash.show()

    def _init_and_launch():
        from config.settings import validate_settings
        from tools import create_tool_executor
        from brain.brain import Brain

        # Step 1: Validate config
        splash.update_status("Validating configuration...")
        QApplication.processEvents()
        warnings = validate_settings()

        # Step 2: Create tool executor
        splash.update_progress(30)
        splash.update_status("Registering tools...")
        QApplication.processEvents()
        tool_executor = create_tool_executor()

        # Step 3: Create Brain
        splash.update_progress(60)
        splash.update_status("Initializing AI engine...")
        QApplication.processEvents()
        brain = Brain(tool_executor=tool_executor)

        # Step 4: Build main window
        splash.update_progress(85)
        splash.update_status("Building interface...")
        QApplication.processEvents()
        window = MainWindow(brain, tool_executor)

        # Done
        splash.update_progress(100)
        splash.update_status("Ready")
        QApplication.processEvents()

        splash.finish(window)
        window.show()

        # Show warnings if any
        if warnings:
            from PySide6.QtWidgets import QMessageBox
            warning_text = "\n".join(f"- {w}" for w in warnings)
            QMessageBox.warning(
                window, "Configuration Warnings",
                f"Some settings are missing:\n\n{warning_text}\n\n"
                "You can configure them in Settings.",
                QMessageBox.StandardButton.Ok,
            )

        sys.exit(app.exec())

    QTimer.singleShot(100, _init_and_launch)
    sys.exit(app.exec())


if __name__ == "__main__":
    run_desktop()