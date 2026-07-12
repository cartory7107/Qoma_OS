"""Qoma OS — Tools Page.

Displays all registered tools from the existing ToolExecutor / ToolRegistry.
Shows tool name, description, and parameters.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QScrollArea, QFrame, QLineEdit, QSizePolicy,
)


class ToolsPage(QWidget):
    """Tool registry viewer connected to existing ToolExecutor."""

    def __init__(self, tool_executor, parent=None):
        super().__init__(parent)
        self.tool_executor = tool_executor
        self._all_tools = []
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QLabel("Tools")
        header.setObjectName("pageHeader")
        layout.addWidget(header)

        sub = QLabel("All registered tools available to the AI")
        sub.setObjectName("pageSubheader")
        layout.addWidget(sub)

        # Stats
        self._stats = QLabel("")
        self._stats.setObjectName("settingLabel")
        self._stats.setStyleSheet("padding: 0 24px; font-size: 12px; color: #7b7bff;")
        layout.addWidget(self._stats)

        # Search
        search_row = QWidget()
        search_row.setStyleSheet("background: transparent;")
        sr_layout = QHBoxLayout(search_row)
        sr_layout.setContentsMargins(24, 4, 24, 8)
        self._search = QLineEdit()
        self._search.setObjectName("searchInput")
        self._search.setPlaceholderText("Filter tools...")
        self._search.textChanged.connect(self._filter_tools)
        sr_layout.addWidget(self._search, 1)
        layout.addWidget(search_row)

        # Scroll area
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._container = QWidget()
        self._container_layout = QVBoxLayout(self._container)
        self._container_layout.setContentsMargins(20, 8, 20, 8)
        self._container_layout.setSpacing(8)
        self._container_layout.addStretch()

        self._scroll.setWidget(self._container)
        layout.addWidget(self._scroll, 1)

    def refresh(self):
        """Reload tools from the registry."""
        self._all_tools = []
        try:
            tools = self.tool_executor.registry.get_all_tools()
            for tool in tools:
                info = {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": [],
                }
                for p in tool.parameters:
                    info["parameters"].append({
                        "name": p.name,
                        "type": p.param_type.__name__ if hasattr(p.param_type, "__name__") else str(p.param_type),
                        "description": p.description,
                        "required": p.required,
                        "default": p.default,
                    })
                self._all_tools.append(info)
        except Exception as e:
            self._all_tools = []

        self._stats.setText(f"  {len(self._all_tools)} tools registered")
        self._render_tools(self._all_tools)

    def _render_tools(self, tools):
        # Clear
        while self._container_layout.count():
            item = self._container_layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        self._container_layout.addStretch()

        if not tools:
            empty = QLabel("No tools found.")
            empty.setStyleSheet("color: #5a5a7a; padding: 20px;")
            self._container_layout.insertWidget(0, empty)
            return

        for tool in tools:
            card = QFrame()
            card.setObjectName("toolCard")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(14, 10, 14, 10)
            card_layout.setSpacing(4)

            # Name
            name = QLabel(tool["name"])
            name.setObjectName("toolName")
            card_layout.addWidget(name)

            # Description
            if tool["description"]:
                desc = QLabel(tool["description"])
                desc.setObjectName("toolDesc")
                desc.setWordWrap(True)
                card_layout.addWidget(desc)

            # Parameters
            params = tool.get("parameters", [])
            if params:
                param_parts = []
                for p in params:
                    req = "required" if p["required"] else "optional"
                    default = f" = {p['default']}" if p["default"] is not None else ""
                    param_parts.append(
                        f'{p["name"]}({p["type"]}, {req}{default})'
                    )
                param_text = "Parameters: " + ", ".join(param_parts)
                param_label = QLabel(param_text)
                param_label.setObjectName("toolParams")
                param_label.setWordWrap(True)
                card_layout.addWidget(param_label)

            idx = self._container_layout.count() - 1
            self._container_layout.insertWidget(idx, card)

    def _filter_tools(self, text):
        if not text.strip():
            self._render_tools(self._all_tools)
            return
        keyword = text.lower()
        filtered = [
            t for t in self._all_tools
            if keyword in t["name"].lower() or keyword in t["description"].lower()
        ]
        self._render_tools(filtered)