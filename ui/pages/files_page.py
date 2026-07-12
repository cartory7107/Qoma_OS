"""Qoma OS — Files Page.

Connects to the existing FileSystemManager module.
Displays workspace files in a tree view with file operations.
"""

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTreeWidget, QTreeWidgetItem, QLineEdit, QPushButton,
    QTextEdit, QMenu, QFileDialog, QInputDialog,
    QAbstractItemView, QSizePolicy, QGroupBox,
)


class FilesPage(QWidget):
    """File manager page connected to FileSystemManager."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._fs = None
        self._current_path = ""

        self._build_ui()

    def _ensure_fs(self):
        if self._fs is None:
            from filesystem.manager import FileSystemManager
            self._fs = FileSystemManager()
        return self._fs

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QLabel("Files")
        header.setObjectName("pageHeader")
        layout.addWidget(header)

        sub = QLabel("Browse and manage your workspace files")
        sub.setObjectName("pageSubheader")
        layout.addWidget(sub)

        # ── Toolbar ─────────────────────────────────
        toolbar = QWidget()
        toolbar.setStyleSheet("background: transparent;")
        tb_layout = QHBoxLayout(toolbar)
        tb_layout.setContentsMargins(24, 4, 24, 8)
        tb_layout.setSpacing(8)

        self._search_input = QLineEdit()
        self._search_input.setObjectName("searchInput")
        self._search_input.setPlaceholderText("Search files...")
        self._search_input.returnPressed.connect(self._search_files)
        self._search_input.textChanged.connect(self._on_search_changed)
        tb_layout.addWidget(self._search_input, 1)

        for text, slot in [
            ("New File", self._create_file),
            ("New Folder", self._create_folder),
            ("Delete", self._delete_selected),
            ("Rename", self._rename_selected),
            ("Refresh", self.refresh),
        ]:
            btn = QPushButton(text)
            btn.setObjectName("fileActionBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(slot)
            tb_layout.addWidget(btn)

        layout.addWidget(toolbar)

        # ── Breadcrumb ──────────────────────────────
        self._breadcrumb = QLabel("workspace/")
        self._breadcrumb.setObjectName("settingLabel")
        self._breadcrumb.setStyleSheet("padding: 4px 24px; font-size: 12px; color: #7b7bff;")
        layout.addWidget(self._breadcrumb)

        # ── Tree View ───────────────────────────────
        self._tree = QTreeWidget()
        self._tree.setObjectName("fileTree")
        self._tree.setHeaderLabels(["Name", "Size", "Modified"])
        self._tree.setColumnWidth(0, 350)
        self._tree.setColumnWidth(1, 80)
        self._tree.setAlternatingRowColors(True)
        self._tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._tree.customContextMenuRequested.connect(self._show_context_menu)
        self._tree.itemDoubleClicked.connect(self._on_item_double_clicked)
        self._tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        layout.addWidget(self._tree, 1)

        # ── File Viewer ─────────────────────────────
        viewer_group = QGroupBox("File Preview")
        viewer_group.setObjectName("settingsGroup")
        viewer_layout = QVBoxLayout(viewer_group)
        viewer_layout.setContentsMargins(14, 20, 14, 14)

        self._viewer = QTextEdit()
        self._viewer.setReadOnly(True)
        self._viewer.setPlaceholderText("Select a file to preview its contents...")
        self._viewer.setMaximumHeight(200)
        viewer_layout.addWidget(self._viewer)

        layout.addWidget(viewer_group)

    # ── Refresh / Populate ───────────────────────────

    def refresh(self):
        self._current_path = ""
        self._breadcrumb.setText("workspace/")
        self._populate_tree("")

    def _populate_tree(self, relative_path):
        self._tree.clear()
        fs = self._ensure_fs()

        try:
            folders = fs.list_folders(relative_path)
            files = fs.list_files(relative_path)
        except Exception as e:
            self._tree.addTopLevelItem(
                QTreeWidgetItem([f"Error: {e}", "", ""])
            )
            return

        # Folders first
        for folder in sorted(folders):
            item = QTreeWidgetItem(["📁  " + folder, "", ""])
            item.setData(0, Qt.ItemDataRole.UserRole, ("folder", str(fs.workspace_path(folder)) if relative_path == "" else str(fs.workspace_path(relative_path + "/" + folder))))
            item.setData(0, Qt.ItemDataRole.UserRole + 1, folder)
            self._tree.addTopLevelItem(item)

        # Then files
        for fname in sorted(files):
            full = fs.workspace_path(fname if relative_path == "" else relative_path + "/" + fname)
            try:
                info = fs.metadata_info(fname if relative_path == "" else relative_path + "/" + fname)
                size = info.get("size", 0)
                size_str = self._format_size(size) if isinstance(size, (int, float)) else str(size)
                modified = info.get("modified", "") if info else ""
            except Exception:
                size_str = ""
                modified = ""

            ext = Path(fname).suffix.lower()
            icon = self._file_icon(ext)
            item = QTreeWidgetItem([f"{icon}  {fname}", size_str, str(modified)[:16]])
            item.setData(0, Qt.ItemDataRole.UserRole, ("file", str(full)))
            item.setData(0, Qt.ItemDataRole.UserRole + 1, fname if relative_path == "" else relative_path + "/" + fname)
            self._tree.addTopLevelItem(item)

    def _format_size(self, size):
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        else:
            return f"{size / (1024 * 1024):.1f} MB"

    def _file_icon(self, ext):
        icons = {
            ".py": "🐍", ".txt": "📄", ".md": "📝", ".json": "📋",
            ".csv": "📊", ".html": "🌐", ".css": "🎨", ".js": "⚡",
            ".ts": "💎", ".png": "🖼", ".jpg": "🖼", ".svg": "🖼",
            ".pdf": "📕", ".zip": "📦", ".git": "📦",
        }
        return icons.get(ext, "📄")

    # ── Navigation ──────────────────────────────────

    def _on_item_double_clicked(self, item, column):
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if not data:
            return
        kind, path = data
        if kind == "folder":
            rel = item.data(0, Qt.ItemDataRole.UserRole + 1)
            self._current_path = rel
            self._breadcrumb.setText(f"workspace/{rel}/")
            self._populate_tree(rel)
        elif kind == "file":
            self._preview_file(path)

    # ── File Operations ──────────────────────────────

    def _create_file(self):
        name, ok = QInputDialog.getText(self, "New File", "File name:")
        if ok and name.strip():
            fs = self._ensure_fs()
            path = f"{self._current_path}/{name.strip()}" if self._current_path else name.strip()
            result = fs.create_file(path)
            self.refresh()
            self._append_viewer(f"[Created] {result}")

    def _create_folder(self):
        name, ok = QInputDialog.getText(self, "New Folder", "Folder name:")
        if ok and name.strip():
            fs = self._ensure_fs()
            path = f"{self._current_path}/{name.strip()}" if self._current_path else name.strip()
            result = fs.create_folder(path)
            self.refresh()
            self._append_viewer(f"[Created] {result}")

    def _delete_selected(self):
        item = self._tree.currentItem()
        if not item:
            return
        rel = item.data(0, Qt.ItemDataRole.UserRole + 1)
        if not rel:
            return
        fs = self._ensure_fs()
        safe, msg = fs.is_safe_to_delete(rel)
        if not safe:
            self._append_viewer(f"[Unsafe] {msg}")
            return
        result = fs.delete(rel)
        self.refresh()
        self._append_viewer(f"[Deleted] {result}")

    def _rename_selected(self):
        item = self._tree.currentItem()
        if not item:
            return
        old_rel = item.data(0, Qt.ItemDataRole.UserRole + 1)
        if not old_rel:
            return
        new_name, ok = QInputDialog.getText(self, "Rename", "New name:", text=old_rel.split("/")[-1])
        if ok and new_name.strip():
            fs = self._ensure_fs()
            result = fs.rename_file(old_rel, new_name.strip())
            self.refresh()
            self._append_viewer(f"[Renamed] {result}")

    def _preview_file(self, path):
        try:
            fs = self._ensure_fs()
            # Derive relative path
            ws = str(fs.workspace_path(""))
            rel = path.replace(ws, "").lstrip("/")
            content = fs.read_file(rel)
            self._viewer.setPlainText(content)
        except Exception as e:
            self._viewer.setPlainText(f"[Error reading file] {e}")

    def _search_files(self):
        keyword = self._search_input.text().strip()
        if not keyword:
            self.refresh()
            return
        fs = self._ensure_fs()
        results = fs.search(self._current_path, keyword)
        self._tree.clear()
        if not results:
            self._tree.addTopLevelItem(QTreeWidgetItem(["No results found", "", ""]))
        for r in results:
            item = QTreeWidgetItem(["📄  " + r, "", ""])
            item.setData(0, Qt.ItemDataRole.UserRole, ("file", str(fs.workspace_path(r))))
            self._tree.addTopLevelItem(item)

    def _on_search_changed(self, text):
        if not text.strip():
            self.refresh()

    # ── Context Menu ─────────────────────────────────

    def _show_context_menu(self, pos):
        item = self._tree.itemAt(pos)
        menu = QMenu(self)
        if item:
            menu.addAction("Preview", lambda: self._on_item_double_clicked(item, 0))
            menu.addSeparator()
            menu.addAction("Rename", self._rename_selected)
            menu.addAction("Delete", self._delete_selected)
            menu.addSeparator()
        menu.addAction("New File", self._create_file)
        menu.addAction("New Folder", self._create_folder)
        menu.addAction("Refresh", self.refresh)
        menu.exec(self._tree.mapToGlobal(pos))

    def _append_viewer(self, text):
        self._viewer.setPlainText(text)