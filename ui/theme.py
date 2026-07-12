"""Qoma OS — Dark Theme Stylesheet.

Inspired by ChatGPT Desktop / Claude Desktop / Cursor aesthetics.
Clean, modern, minimal — dark background with subtle accents.
"""

STYLESHEET = """
/* ───────────────────────────────────────────────────
   GLOBAL
   ─────────────────────────────────────────────────── */
QWidget {
    background-color: #1a1a2e;
    color: #e0e0e0;
    font-family: "Inter", "Segoe UI", "SF Pro Display", sans-serif;
    font-size: 13px;
}

/* ───────────────────────────────────────────────────
   SCROLLBARS
   ─────────────────────────────────────────────────── */
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #3a3a5c;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #4a4a6c;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}

QScrollBar:horizontal {
    background: transparent;
    height: 8px;
}
QScrollBar::handle:horizontal {
    background: #3a3a5c;
    border-radius: 4px;
    min-width: 30px;
}
QScrollBar::handle:horizontal:hover {
    background: #4a4a6c;
}

/* ───────────────────────────────────────────────────
   MAIN WINDOW
   ─────────────────────────────────────────────────── */
#mainWindow {
    background-color: #1a1a2e;
}

/* ───────────────────────────────────────────────────
   SIDEBAR
   ─────────────────────────────────────────────────── */
#sidebar {
    background-color: #16162a;
    border-right: 1px solid #2a2a4a;
}

#sidebar QLabel#logoLabel {
    font-size: 18px;
    font-weight: 700;
    color: #ffffff;
    padding: 0;
}

#sidebar QLabel#versionLabel {
    font-size: 10px;
    color: #6a6a8a;
    padding: 0;
}

#sidebarBtn {
    background-color: transparent;
    border: none;
    border-radius: 8px;
    padding: 10px 14px;
    text-align: left;
    color: #a0a0b8;
    font-size: 13px;
    font-weight: 500;
}

#sidebarBtn:hover {
    background-color: #222244;
    color: #e0e0e0;
}

#sidebarBtn:checked {
    background-color: #2a2a5a;
    color: #7b7bff;
    border-left: 3px solid #7b7bff;
}

/* ───────────────────────────────────────────────────
   CHAT PAGE
   ─────────────────────────────────────────────────── */
#chatMessages {
    background-color: #1a1a2e;
    border: none;
}

#chatInput {
    background-color: #222244;
    border: 1px solid #2a2a4a;
    border-radius: 12px;
    padding: 12px 16px;
    color: #e0e0e0;
    font-size: 14px;
    selection-background-color: #4a4a8a;
}

#chatInput:focus {
    border-color: #7b7bff;
}

#chatInput::placeholder {
    color: #5a5a7a;
}

#sendBtn {
    background-color: #7b7bff;
    border: none;
    border-radius: 10px;
    padding: 10px 20px;
    color: #ffffff;
    font-weight: 600;
    font-size: 13px;
}

#sendBtn:hover {
    background-color: #6a6aee;
}

#sendBtn:pressed {
    background-color: #5a5add;
}

#sendBtn:disabled {
    background-color: #3a3a5c;
    color: #6a6a8a;
}

/* ───────────────────────────────────────────────────
   MESSAGE BUBBLES
   ─────────────────────────────────────────────────── */
#userBubble {
    background-color: #2a2a5a;
    border-radius: 12px;
    padding: 10px 14px;
    color: #e0e0e0;
    font-size: 13px;
    max-width: 75%;
}

#aiBubble {
    background-color: #222240;
    border: 1px solid #2a2a4a;
    border-radius: 12px;
    padding: 10px 14px;
    color: #e0e0e0;
    font-size: 13px;
    max-width: 80%;
}

#msgLabel {
    font-size: 13px;
    line-height: 1.5;
    color: #e0e0e0;
}

#msgTime {
    font-size: 10px;
    color: #5a5a7a;
}

/* ───────────────────────────────────────────────────
   BROWSER PAGE
   ─────────────────────────────────────────────────── */
#browserUrlBar {
    background-color: #222244;
    border: 1px solid #2a2a4a;
    border-radius: 8px;
    padding: 8px 14px;
    color: #e0e0e0;
    font-size: 13px;
    selection-background-color: #4a4a8a;
}

#browserUrlBar:focus {
    border-color: #7b7bff;
}

#browserNavBtn {
    background-color: #222244;
    border: 1px solid #2a2a4a;
    border-radius: 6px;
    padding: 6px 12px;
    color: #a0a0b8;
    font-size: 12px;
}

#browserNavBtn:hover {
    background-color: #2a2a5a;
    color: #e0e0e0;
}

#browserNavBtn:disabled {
    color: #4a4a6a;
}

/* ───────────────────────────────────────────────────
   FILES PAGE
   ─────────────────────────────────────────────────── */
#fileTree, #fileTable {
    background-color: #1a1a2e;
    border: none;
    alternate-background-color: #1e1e36;
    color: #e0e0e0;
    font-size: 13px;
    gridline-color: #2a2a4a;
}

#fileTree::item, #fileTable::item {
    padding: 4px 8px;
    border: none;
}

#fileTree::item:selected, #fileTable::item:selected {
    background-color: #2a2a5a;
    color: #ffffff;
}

QHeaderView::section {
    background-color: #1e1e36;
    color: #a0a0b8;
    border: none;
    border-bottom: 1px solid #2a2a4a;
    padding: 6px 10px;
    font-weight: 600;
    font-size: 12px;
}

/* ───────────────────────────────────────────────────
   MEMORY PAGE
   ─────────────────────────────────────────────────── */
#memoryCard {
    background-color: #222240;
    border: 1px solid #2a2a4a;
    border-radius: 10px;
    padding: 14px;
}

#memoryTitle {
    font-size: 13px;
    font-weight: 600;
    color: #c0c0d0;
}

#memoryText {
    font-size: 12px;
    color: #a0a0b8;
    line-height: 1.5;
}

/* ───────────────────────────────────────────────────
   TOOLS PAGE
   ─────────────────────────────────────────────────── */
#toolCard {
    background-color: #222240;
    border: 1px solid #2a2a4a;
    border-radius: 10px;
    padding: 14px;
}

#toolName {
    font-size: 13px;
    font-weight: 600;
    color: #7b7bff;
}

#toolDesc {
    font-size: 12px;
    color: #a0a0b8;
}

#toolParams {
    font-size: 11px;
    color: #6a6a8a;
}

/* ───────────────────────────────────────────────────
   SETTINGS PAGE
   ─────────────────────────────────────────────────── */
#settingsGroup {
    background-color: #222240;
    border: 1px solid #2a2a4a;
    border-radius: 10px;
    margin-top: 8px;
    padding-top: 16px;
}

#settingsGroup QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 8px;
    color: #7b7bff;
    font-weight: 600;
    font-size: 13px;
}

#settingLabel {
    font-size: 12px;
    color: #a0a0b8;
}

#settingCombo, #settingInput, #settingSpin {
    background-color: #1a1a2e;
    border: 1px solid #2a2a4a;
    border-radius: 6px;
    padding: 6px 10px;
    color: #e0e0e0;
    font-size: 13px;
    min-height: 28px;
}

#settingCombo:focus, #settingInput:focus, #settingSpin:focus {
    border-color: #7b7bff;
}

#settingCombo QAbstractItemView {
    background-color: #222244;
    border: 1px solid #2a2a4a;
    color: #e0e0e0;
    selection-background-color: #2a2a5a;
}

#settingCheckBox {
    spacing: 8px;
    color: #a0a0b8;
    font-size: 12px;
}

#settingCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #3a3a5c;
    background-color: #1a1a2e;
}

#settingCheckBox::indicator:checked {
    background-color: #7b7bff;
    border-color: #7b7bff;
}

#saveSettingsBtn {
    background-color: #7b7bff;
    border: none;
    border-radius: 8px;
    padding: 8px 24px;
    color: #ffffff;
    font-weight: 600;
    font-size: 13px;
}

#saveSettingsBtn:hover {
    background-color: #6a6aee;
}

/* ───────────────────────────────────────────────────
   SPLASH SCREEN
   ─────────────────────────────────────────────────── */
#splashScreen {
    background-color: #16162a;
}

#splashTitle {
    font-size: 36px;
    font-weight: 700;
    color: #ffffff;
}

#splashVersion {
    font-size: 14px;
    color: #6a6a8a;
}

#splashStatus {
    font-size: 12px;
    color: #5a5a7a;
}

#splashProgress {
    background-color: #222244;
    border: none;
    border-radius: 4px;
    max-height: 4px;
}

#splashProgress::chunk {
    background-color: #7b7bff;
    border-radius: 4px;
}

/* ───────────────────────────────────────────────────
   STATUS BAR
   ─────────────────────────────────────────────────── */
#statusBar {
    background-color: #16162a;
    border-top: 1px solid #2a2a4a;
    color: #5a5a7a;
    font-size: 11px;
    padding: 2px 8px;
}

/* ───────────────────────────────────────────────────
   PAGE HEADER
   ─────────────────────────────────────────────────── */
#pageHeader {
    font-size: 22px;
    font-weight: 700;
    color: #ffffff;
    padding: 20px 24px 4px 24px;
}

#pageSubheader {
    font-size: 12px;
    color: #6a6a8a;
    padding: 0 24px 12px 24px;
}

/* ───────────────────────────────────────────────────
   TAB WIDGET (Settings)
   ─────────────────────────────────────────────────── */
QTabWidget::pane {
    border: none;
    background-color: transparent;
}

QTabBar::tab {
    background-color: transparent;
    border: none;
    padding: 10px 18px;
    color: #6a6a8a;
    font-size: 12px;
    font-weight: 500;
    border-bottom: 2px solid transparent;
}

QTabBar::tab:selected {
    color: #7b7bff;
    border-bottom: 2px solid #7b7bff;
}

QTabBar::tab:hover:!selected {
    color: #a0a0b8;
}

/* ───────────────────────────────────────────────────
   LINE EDIT SEARCH
   ─────────────────────────────────────────────────── */
#searchInput {
    background-color: #222244;
    border: 1px solid #2a2a4a;
    border-radius: 8px;
    padding: 8px 14px 8px 36px;
    color: #e0e0e0;
    font-size: 13px;
}

#searchInput:focus {
    border-color: #7b7bff;
}

/* ───────────────────────────────────────────────────
   PUSH BUTTONS (generic)
   ─────────────────────────────────────────────────── */
QPushButton {
    background-color: #222244;
    border: 1px solid #2a2a4a;
    border-radius: 8px;
    padding: 8px 16px;
    color: #e0e0e0;
    font-size: 12px;
}

QPushButton:hover {
    background-color: #2a2a5a;
    border-color: #3a3a6a;
}

QPushButton:pressed {
    background-color: #1e1e3a;
}

QPushButton:disabled {
    background-color: #1a1a2e;
    color: #4a4a6a;
    border-color: #2a2a4a;
}

/* ───────────────────────────────────────────────────
   TEXT AREA
   ─────────────────────────────────────────────────── */
QTextEdit, QPlainTextEdit {
    background-color: #222244;
    border: 1px solid #2a2a4a;
    border-radius: 8px;
    padding: 10px;
    color: #e0e0e0;
    font-size: 13px;
    selection-background-color: #4a4a8a;
}

QTextEdit:focus, QPlainTextEdit:focus {
    border-color: #7b7bff;
}

/* ───────────────────────────────────────────────────
   SPLITTER
   ─────────────────────────────────────────────────── */
QSplitter::handle {
    background-color: #2a2a4a;
    width: 1px;
}

QSplitter::handle:hover {
    background-color: #4a4a6a;
}

/* ───────────────────────────────────────────────────
   TOOLTIP
   ─────────────────────────────────────────────────── */
QToolTip {
    background-color: #222244;
    border: 1px solid #3a3a5c;
    border-radius: 6px;
    padding: 6px 10px;
    color: #e0e0e0;
    font-size: 12px;
}

/* ───────────────────────────────────────────────────
   MENU
   ─────────────────────────────────────────────────── */
QMenu {
    background-color: #222244;
    border: 1px solid #2a2a4a;
    border-radius: 8px;
    padding: 4px;
}

QMenu::item {
    padding: 6px 24px;
    border-radius: 4px;
}

QMenu::item:selected {
    background-color: #2a2a5a;
}

QMenu::separator {
    height: 1px;
    background: #2a2a4a;
    margin: 4px 8px;
}

/* ───────────────────────────────────────────────────
   FILE ACTION BUTTONS
   ─────────────────────────────────────────────────── */
#fileActionBtn {
    background-color: transparent;
    border: none;
    border-radius: 6px;
    padding: 6px;
    color: #a0a0b8;
}

#fileActionBtn:hover {
    background-color: #2a2a5a;
    color: #7b7bff;
}

/* ───────────────────────────────────────────────────
   MEMORY TABS
   ─────────────────────────────────────────────────── */
#memoryTabBtn {
    background-color: transparent;
    border: none;
    border-radius: 8px;
    padding: 8px 16px;
    color: #6a6a8a;
    font-size: 12px;
    font-weight: 500;
}

#memoryTabBtn:checked {
    background-color: #2a2a5a;
    color: #7b7bff;
}

#memoryTabBtn:hover:!checked {
    color: #a0a0b8;
}
"""