"""Qoma OS — Settings Page.

Allows configuring AI Provider, Browser, Theme, Workspace, and API Keys.
Reads/writes the .env file directly.
"""

import os
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QLineEdit, QCheckBox, QSpinBox,
    QPushButton, QGroupBox, QFileDialog, QTabWidget,
    QMessageBox, QScrollArea,
)

from config.constants import SUPPORTED_PROVIDERS
from config.settings import (
    AI_PROVIDER, MODEL, BROWSER_TYPE, BROWSER_HEADLESS,
    BROWSER_MODE, OLLAMA_BASE_URL, WORKSPACE_DIR,
    MAX_CONVERSATION_MESSAGES, LOG_LEVEL,
)


class SettingsPage(QWidget):
    """Settings page for configuring Qoma OS."""

    settings_saved = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._env_path = Path(".env")
        self._build_ui()
        self._load_current_settings()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QLabel("Settings")
        header.setObjectName("pageHeader")
        layout.addWidget(header)

        sub = QLabel("Configure AI providers, browser, and workspace")
        sub.setObjectName("pageSubheader")
        layout.addWidget(sub)

        # Tabs
        self._tabs = QTabWidget()
        self._tabs.setDocumentMode(True)

        # ── AI Provider Tab ─────────────────────────
        provider_tab = QWidget()
        provider_scroll = QScrollArea()
        provider_scroll.setWidgetResizable(True)
        provider_scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        p_inner = QWidget()
        p_layout = QVBoxLayout(p_inner)
        p_layout.setContentsMargins(20, 12, 20, 12)
        p_layout.setSpacing(12)

        # Provider selection
        prov_group = QGroupBox("AI Provider")
        prov_group.setObjectName("settingsGroup")
        pg_layout = QVBoxLayout(prov_group)
        pg_layout.setContentsMargins(14, 20, 14, 14)
        pg_layout.setSpacing(10)

        row = QHBoxLayout()
        row.addWidget(self._make_label("Provider"))
        self._provider_combo = QComboBox()
        self._provider_combo.setObjectName("settingCombo")
        self._provider_combo.addItems(SUPPORTED_PROVIDERS)
        self._provider_combo.currentTextChanged.connect(self._on_provider_changed)
        row.addWidget(self._provider_combo, 1)
        pg_layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(self._make_label("Model"))
        self._model_input = QLineEdit()
        self._model_input.setObjectName("settingInput")
        row.addWidget(self._model_input, 1)
        pg_layout.addLayout(row)

        p_layout.addWidget(prov_group)

        # API Keys
        keys_group = QGroupBox("API Keys")
        keys_group.setObjectName("settingsGroup")
        kg_layout = QVBoxLayout(keys_group)
        kg_layout.setContentsMargins(14, 20, 14, 14)
        kg_layout.setSpacing(10)

        self._key_inputs = {}
        for key_name, label in [
            ("GEMINI_API_KEY", "Gemini"),
            ("OPENAI_API_KEY", "OpenAI"),
            ("CLAUDE_API_KEY", "Claude"),
            ("DEEPSEEK_API_KEY", "DeepSeek"),
            ("OPENROUTER_API_KEY", "OpenRouter"),
        ]:
            row = QHBoxLayout()
            row.addWidget(self._make_label(label))
            inp = QLineEdit()
            inp.setObjectName("settingInput")
            inp.setEchoMode(QLineEdit.EchoMode.Password)
            inp.setPlaceholderText(f"Enter {label} API key...")
            row.addWidget(inp, 1)
            show_btn = QPushButton("Show")
            show_btn.setFixedWidth(50)
            show_btn.clicked.connect(lambda checked, i=inp: self._toggle_password(i, show_btn))
            row.addWidget(show_btn)
            kg_layout.addLayout(row)
            self._key_inputs[key_name] = inp

        p_layout.addWidget(keys_group)
        p_layout.addStretch()

        provider_scroll.setWidget(p_inner)
        self._tabs.addTab(provider_scroll, "AI Provider")

        # ── Browser Tab ─────────────────────────────
        browser_tab = QWidget()
        browser_scroll = QScrollArea()
        browser_scroll.setWidgetResizable(True)
        browser_scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        b_inner = QWidget()
        b_layout = QVBoxLayout(b_inner)
        b_layout.setContentsMargins(20, 12, 20, 12)
        b_layout.setSpacing(12)

        br_group = QGroupBox("Browser Configuration")
        br_group.setObjectName("settingsGroup")
        bg_layout = QVBoxLayout(br_group)
        bg_layout.setContentsMargins(14, 20, 14, 14)
        bg_layout.setSpacing(10)

        row = QHBoxLayout()
        row.addWidget(self._make_label("Browser Engine"))
        self._browser_type_combo = QComboBox()
        self._browser_type_combo.setObjectName("settingCombo")
        self._browser_type_combo.addItems(["chromium", "firefox", "webkit"])
        row.addWidget(self._browser_type_combo, 1)
        bg_layout.addLayout(row)

        self._headless_check = QCheckBox("Headless Mode")
        self._headless_check.setObjectName("settingCheckBox")
        bg_layout.addWidget(self._headless_check)

        row = QHBoxLayout()
        row.addWidget(self._make_label("Browser Mode"))
        self._browser_mode_combo = QComboBox()
        self._browser_mode_combo.setObjectName("settingCombo")
        self._browser_mode_combo.addItems(["temporary", "persistent", "user_profile"])
        row.addWidget(self._browser_mode_combo, 1)
        bg_layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(self._make_label("Profile Path"))
        self._profile_path_input = QLineEdit()
        self._profile_path_input.setObjectName("settingInput")
        self._profile_path_input.setPlaceholderText("Path to Chrome profile...")
        row.addWidget(self._profile_path_input, 1)
        browse_btn = QPushButton("Browse")
        browse_btn.setFixedWidth(70)
        browse_btn.clicked.connect(self._browse_profile)
        row.addWidget(browse_btn)
        bg_layout.addLayout(row)

        b_layout.addWidget(br_group)
        b_layout.addStretch()

        browser_scroll.setWidget(b_inner)
        self._tabs.addTab(browser_tab, "Browser")

        # ── Workspace Tab ───────────────────────────
        ws_tab = QWidget()
        ws_scroll = QScrollArea()
        ws_scroll.setWidgetResizable(True)
        ws_scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        w_inner = QWidget()
        w_layout = QVBoxLayout(w_inner)
        w_layout.setContentsMargins(20, 12, 20, 12)
        w_layout.setSpacing(12)

        ws_group = QGroupBox("Workspace")
        ws_group.setObjectName("settingsGroup")
        wg_layout = QVBoxLayout(ws_group)
        wg_layout.setContentsMargins(14, 20, 14, 14)
        wg_layout.setSpacing(10)

        row = QHBoxLayout()
        row.addWidget(self._make_label("Workspace Dir"))
        self._workspace_input = QLineEdit()
        self._workspace_input.setObjectName("settingInput")
        self._workspace_input.setPlaceholderText("workspace")
        row.addWidget(self._workspace_input, 1)
        w_layout.addWidget(ws_group)
        wg_layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(self._make_label("Max Messages"))
        self._max_messages_spin = QSpinBox()
        self._max_messages_spin.setObjectName("settingSpin")
        self._max_messages_spin.setRange(10, 200)
        self._max_messages_spin.setValue(50)
        row.addWidget(self._max_messages_spin, 1)
        wg_layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(self._make_label("Log Level"))
        self._log_level_combo = QComboBox()
        self._log_level_combo.setObjectName("settingCombo")
        self._log_level_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
        row.addWidget(self._log_level_combo, 1)
        wg_layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(self._make_label("Ollama URL"))
        self._ollama_url_input = QLineEdit()
        self._ollama_url_input.setObjectName("settingInput")
        self._ollama_url_input.setPlaceholderText("http://localhost:11434")
        row.addWidget(self._ollama_url_input, 1)
        wg_layout.addLayout(row)

        w_layout.addStretch()

        ws_scroll.setWidget(w_inner)
        self._tabs.addTab(ws_tab, "Workspace")

        # ── Theme Tab ───────────────────────────────
        theme_tab = QWidget()
        theme_scroll = QScrollArea()
        theme_scroll.setWidgetResizable(True)
        theme_scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        t_inner = QWidget()
        t_layout = QVBoxLayout(t_inner)
        t_layout.setContentsMargins(20, 12, 20, 12)
        t_layout.setSpacing(12)

        theme_group = QGroupBox("Theme")
        theme_group.setObjectName("settingsGroup")
        tg_layout = QVBoxLayout(theme_group)
        tg_layout.setContentsMargins(14, 20, 14, 14)
        tg_layout.setSpacing(10)

        row = QHBoxLayout()
        row.addWidget(self._make_label("Theme"))
        self._theme_combo = QComboBox()
        self._theme_combo.setObjectName("settingCombo")
        self._theme_combo.addItems(["Dark", "Light (Coming Soon)"])
        self._theme_combo.setEnabled(False)
        row.addWidget(self._theme_combo, 1)
        tg_layout.addLayout(row)

        note = QLabel("Dark theme is currently the only available theme.\nMore themes will be added in future updates.")
        note.setObjectName("settingLabel")
        note.setWordWrap(True)
        tg_layout.addWidget(note)

        t_layout.addWidget(theme_group)
        t_layout.addStretch()

        theme_scroll.setWidget(t_inner)
        self._tabs.addTab(theme_tab, "Theme")

        layout.addWidget(self._tabs, 1)

        # Save button
        save_row = QWidget()
        save_row.setStyleSheet("background: transparent;")
        save_layout = QHBoxLayout(save_row)
        save_layout.setContentsMargins(20, 8, 20, 16)
        save_layout.addStretch()

        self._save_btn = QPushButton("Save Settings")
        self._save_btn.setObjectName("saveSettingsBtn")
        self._save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._save_btn.clicked.connect(self._save_settings)
        save_layout.addWidget(self._save_btn)

        layout.addWidget(save_row)

    # ── Helpers ──────────────────────────────────────

    def _make_label(self, text):
        label = QLabel(text)
        label.setObjectName("settingLabel")
        label.setFixedWidth(120)
        return label

    def _toggle_password(self, input_field, btn):
        if input_field.echoMode() == QLineEdit.EchoMode.Password:
            input_field.setEchoMode(QLineEdit.EchoMode.Normal)
            btn.setText("Hide")
        else:
            input_field.setEchoMode(QLineEdit.EchoMode.Password)
            btn.setText("Show")

    def _browse_profile(self):
        path = QFileDialog.getExistingDirectory(self, "Select Chrome Profile Directory")
        if path:
            self._profile_path_input.setText(path)

    def _on_provider_changed(self, provider):
        """Update model suggestion when provider changes."""
        defaults = {
            "gemini": "gemini-2.0-flash",
            "openai": "gpt-4o-mini",
            "claude": "claude-sonnet-4-20250514",
            "deepseek": "deepseek-chat",
            "ollama": "llama3",
            "openrouter": "openai/gpt-4o-mini",
        }
        self._model_input.setText(defaults.get(provider, ""))

    # ── Load Settings ────────────────────────────────

    def _load_current_settings(self):
        """Load current values from environment/config."""
        self._provider_combo.setCurrentText(AI_PROVIDER)
        self._model_input.setText(MODEL)
        self._browser_type_combo.setCurrentText(BROWSER_TYPE)
        self._headless_check.setChecked(BROWSER_HEADLESS)
        self._browser_mode_combo.setCurrentText(BROWSER_MODE)
        self._profile_path_input.setText(os.getenv("CHROME_PROFILE_PATH", ""))
        self._workspace_input.setText(str(WORKSPACE_DIR))
        self._max_messages_spin.setValue(MAX_CONVERSATION_MESSAGES)
        self._log_level_combo.setCurrentText(LOG_LEVEL)
        self._ollama_url_input.setText(OLLAMA_BASE_URL)

        # Load API keys from env
        for key_name, inp in self._key_inputs.items():
            val = os.getenv(key_name, "")
            inp.setText(val)

    # ── Save Settings ────────────────────────────────

    def _save_settings(self):
        """Write all settings to .env file."""
        env_lines = []

        # AI Provider
        env_lines.append(f"AI_PROVIDER={self._provider_combo.currentText()}")
        env_lines.append(f"MODEL={self._model_input.text().strip()}")

        # API Keys
        for key_name, inp in self._key_inputs.items():
            val = inp.text().strip()
            env_lines.append(f"{key_name}={val}")

        env_lines.append(f"OLLAMA_BASE_URL={self._ollama_url_input.text().strip()}")

        # Browser
        env_lines.append("")
        env_lines.append(f"BROWSER_TYPE={self._browser_type_combo.currentText()}")
        env_lines.append(f"BROWSER_HEADLESS={'true' if self._headless_check.isChecked() else 'false'}")
        env_lines.append(f"BROWSER_MODE={self._browser_mode_combo.currentText()}")
        env_lines.append(f"CHROME_PROFILE_PATH={self._profile_path_input.text().strip()}")

        # Memory & Workspace
        env_lines.append("")
        env_lines.append(f"MAX_CONVERSATION_MESSAGES={self._max_messages_spin.value()}")
        env_lines.append(f"WORKSPACE_DIR={self._workspace_input.text().strip()}")
        env_lines.append(f"LOG_LEVEL={self._log_level_combo.currentText()}")

        content = "\n".join(env_lines) + "\n"

        try:
            self._env_path.write_text(content)
            QMessageBox.information(
                self, "Settings Saved",
                "Settings have been saved to .env.\n\n"
                "Restart Qoma OS for changes to take full effect.",
                QMessageBox.StandardButton.Ok,
            )
            self.settings_saved.emit()
        except Exception as e:
            QMessageBox.critical(
                self, "Error",
                f"Failed to save settings:\n{e}",
                QMessageBox.StandardButton.Ok,
            )