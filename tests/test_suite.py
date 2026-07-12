"""Comprehensive tests for Qoma OS core modules.

Run: python -m tests.test_suite
"""

import sys
import os
import tempfile
import json
from pathlib import Path

# Ensure project root is in path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def separator(title: str) -> None:
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}")


def test_result(name: str, passed: bool, detail: str = "") -> None:
    status = "PASS" if passed else "FAIL"
    msg = f"  [{status}] {name}"
    if detail:
        msg += f" — {detail}"
    print(msg)


# =====================================================
# Safety Engine Tests
# =====================================================

def test_safety_engine():
    separator("Safety Engine")

    from filesystem.safety import SafetyEngine
    engine = SafetyEngine()

    # Test empty path
    safe, reason = engine.is_safe("")
    test_result("Empty path blocked", not safe, reason)

    # Test non-existent path
    safe, reason = engine.is_safe("/nonexistent/path/that/does/not/exist")
    test_result("Non-existent path blocked", not safe, reason)

    # Test delete method exists
    assert hasattr(engine, "delete"), "SafetyEngine must have delete() method"
    test_result("delete() method exists", True)

    # Test delete on non-existent
    result = engine.delete("/nonexistent/path")
    test_result("Delete non-existent returns error", "Blocked" in result, result)


# =====================================================
# Task Tests
# =====================================================

def test_task_model():
    separator("Task Model")

    from tasks.task import Task, TaskStatus

    task = Task(task_type="chat", description="Hello")
    test_result("Task created with ID", bool(task.id), f"id={task.id}")
    test_result("Task has status", task.status == TaskStatus.PENDING)
    test_result("Task has timestamp", bool(task.created_at))

    task.mark_running()
    test_result("Task status -> running", task.status == TaskStatus.RUNNING)

    task.mark_completed("Done!")
    test_result("Task status -> completed", task.status == TaskStatus.COMPLETED)
    test_result("Task result set", task.result == "Done!")

    task.mark_failed("Error X")
    test_result("Task status -> failed", task.status == TaskStatus.FAILED)
    test_result("Task error set", task.error == "Error X")


# =====================================================
# Task Queue Tests
# =====================================================

def test_task_queue():
    separator("Task Queue")

    from tasks.task import Task
    from tasks.queue import TaskQueue

    queue = TaskQueue()
    test_result("Queue is empty", queue.is_empty())

    queue.add(Task(task_type="chat", description="A"))
    queue.add(Task(task_type="browser", description="B"))
    test_result("Queue has 2 items", queue.size() == 2)

    first = queue.get_next()
    test_result("FIFO order", first.description == "A")
    test_result("Queue has 1 item", queue.size() == 1)

    second = queue.get_next()
    test_result("Second item", second.description == "B")
    test_result("Queue is empty", queue.is_empty())

    stats = queue.stats()
    test_result("Stats work", stats["pending"] == 0 and stats["total_added"] == 2)


# =====================================================
# Planner Tests
# =====================================================

def test_planner():
    separator("Planner")

    from tasks.planner import Planner

    planner = Planner()

    # Browser commands
    tasks = planner.create_plan("open youtube")
    test_result("Open website", tasks[0].task_type == "browser")

    tasks = planner.create_plan("search google python tutorial")
    test_result("Google search", tasks[0].task_type == "browser")

    tasks = planner.create_plan("search youtube music")
    test_result("YouTube search", tasks[0].task_type == "browser")

    # Filesystem commands
    tasks = planner.create_plan("create file hello.txt")
    test_result("Create file", tasks[0].task_type == "filesystem" and tasks[0].action == "create_file")

    tasks = planner.create_plan("list files")
    test_result("List files", tasks[0].task_type == "filesystem" and tasks[0].action == "list_files")

    tasks = planner.create_plan("rename old.txt to new.txt")
    test_result("Rename file", tasks[0].action == "rename_file")

    tasks = planner.create_plan("delete test.txt")
    test_result("Delete file", tasks[0].action == "delete_file")

    tasks = planner.create_plan("create folder mydir")
    test_result("Create folder", tasks[0].action == "create_folder")

    # Git commands
    tasks = planner.create_plan("git status")
    test_result("Git command", tasks[0].task_type == "git")

    # Terminal commands
    tasks = planner.create_plan("run ls -la")
    test_result("Terminal command", tasks[0].task_type == "terminal")

    # Chat fallback
    tasks = planner.create_plan("What is the meaning of life?")
    test_result("Chat fallback", tasks[0].task_type == "chat")


# =====================================================
# Tool System Tests
# =====================================================

def test_tool_system():
    separator("Tool System")

    from tools.base import Tool, ToolParameter
    from tools.registry import ToolRegistry
    from tools.executor import ToolExecutor

    # Test Tool base class
    class DemoTool(Tool):
        name = "demo"
        description = "A demo tool."
        parameters = [
            ToolParameter("message", str, "Message to echo", required=True),
            ToolParameter("count", int, "Repeat count", required=False, default=1),
        ]

        def execute(self, message: str = "", count: int = 1) -> str:
            return (message + " ") * count

    tool = DemoTool()

    # Test validation
    valid, err = tool.validate(message="hello")
    test_result("Validation passes", valid)

    valid, err = tool.validate()
    test_result("Missing required fails", not valid)

    # Test safe_execute
    result = tool.safe_execute(message="hi", count=3)
    test_result("Safe execute works", result == "hi hi hi ")

    result = tool.safe_execute()
    test_result("Safe execute handles validation", "Error" in result)

    # Test registry
    registry = ToolRegistry()
    registry.register(tool)
    test_result("Registry count", registry.count() == 1)
    test_result("Registry get", registry.get("demo") is not None)
    test_result("Registry list", "demo" in registry.list_tools())

    # Test executor
    executor = ToolExecutor()
    executor.register(tool)
    result = executor.execute("demo", message="test")
    test_result("Executor execute", result == "test ")
    test_result("Executor list", "demo" in executor.list_tools())
    test_result("Tool descriptions", len(executor.get_tool_descriptions()) > 0)


# =====================================================
# Memory Tests
# =====================================================

def test_memory_system():
    separator("Memory System")

    with tempfile.TemporaryDirectory() as tmpdir:
        from memory.storage import Storage
        from memory.conversation import Conversation
        from memory.memory import Memory

        # Test Storage
        storage_path = Path(tmpdir) / "test_history.json"
        storage = Storage(file_path=storage_path)
        test_result("Storage creates file", storage_path.exists())

        storage.save([{"role": "user", "content": "hello"}])
        loaded = storage.load()
        test_result("Storage save/load", loaded[0]["content"] == "hello")

        # Test Conversation
        conv_path = Path(tmpdir) / "conv.json"
        conv = Conversation(storage=Storage(file_path=conv_path))

        conv.add_user_message("Hi")
        conv.add_ai_message("Hello!")
        history = conv.get_history()
        test_result("Conversation history", len(history) == 2)
        test_result("Message order", history[0]["role"] == "user")

        # Test limit
        for i in range(10):
            conv.add_user_message(f"msg {i}")
            conv.add_ai_message(f"resp {i}")
        limited = conv.get_history(limit=4)
        test_result("History limit", len(limited) == 4)

        # Test Memory with working/long-term/preference
        mem_path = Path(tmpdir) / "mem"
        mem_path.mkdir()

        class TestMemory(Memory):
            def __init__(self, base_path):
                self.conversation = Conversation()
                self._working_memory = {}
                self._long_term_memory_path = base_path / "long_term.json"
                self._preference_memory_path = base_path / "preferences.json"
                self._ensure_memory_files()

        mem = TestMemory(mem_path)

        mem.set_working("project", "test-project")
        test_result("Working memory set", mem.get_working("project") == "test-project")

        mem.save_long_term("editor", "VS Code")
        test_result("Long-term memory", mem.get_long_term("editor") == "VS Code")

        mem.save_preference("style", "concise")
        test_result("Preference memory", mem.get_preference("style") == "concise")


# =====================================================
# Config Tests
# =====================================================

def test_config():
    separator("Configuration")

    from config.constants import (
        APP_NAME, VERSION, SUPPORTED_PROVIDERS,
        BROWSER_MODE_TEMPORARY, BROWSER_MODE_PERSISTENT,
        TASK_CHAT, TASK_BROWSER, TASK_FILESYSTEM,
        MAX_CONTEXT_MESSAGES, MAX_TOOL_RETRIES,
    )

    test_result("App name", APP_NAME == "Qoma OS")
    test_result("Version", VERSION == "0.2.0")
    test_result("Providers list", len(SUPPORTED_PROVIDERS) >= 5)
    test_result("Task types defined", all([TASK_CHAT, TASK_BROWSER, TASK_FILESYSTEM]))
    test_result("Constants set", MAX_CONTEXT_MESSAGES > 0 and MAX_TOOL_RETRIES > 0)


# =====================================================
# Filesystem Tests
# =====================================================

def test_filesystem():
    separator("Filesystem Manager")

    with tempfile.TemporaryDirectory() as tmpdir:
        # Monkey-patch workspace path
        from filesystem import manager as fs_module
        original_init = fs_module.FileSystemManager.__init__

        def patched_init(self):
            self.workspace = Path(tmpdir)
            self.workspace.mkdir(exist_ok=True)
            from filesystem.paths import PathManager
            from filesystem.file import FileEngine
            from filesystem.folder import FolderEngine
            from filesystem.operations import OperationsEngine
            from filesystem.safety import SafetyEngine
            from filesystem.metadata import MetadataEngine
            self.paths = PathManager()
            self.files = FileEngine()
            self.folders = FolderEngine()
            self.operations = OperationsEngine()
            self.safety = SafetyEngine()
            self.metadata = MetadataEngine()

        fs_module.FileSystemManager.__init__ = patched_init
        try:
            fs = fs_module.FileSystemManager()

            # Create and read file
            fs.create_file("test.txt")
            test_result("Create file", (Path(tmpdir) / "test.txt").exists())

            fs.write_file("hello.py", "print('hello')")
            content = fs.read_file("hello.py")
            test_result("Write/read file", content == "print('hello')")

            # Append
            fs.append_file("hello.py", "\nprint('world')")
            content = fs.read_file("hello.py")
            test_result("Append file", "world" in content)

            # Create folder
            fs.create_folder("subdir")
            test_result("Create folder", (Path(tmpdir) / "subdir").is_dir())

            # List files
            files = fs.list_files()
            test_result("List files", "test.txt" in files)

            # Search
            results = fs.search("", "hello")
            test_result("Search works", len(results) > 0)

            # Metadata
            info = fs.metadata_info("test.txt")
            test_result("Metadata", info["name"] == "test.txt" and info["is_file"])

            # Rename
            fs.rename_file("test.txt", "renamed.txt")
            test_result("Rename", (Path(tmpdir) / "renamed.txt").exists())

            # Copy
            fs.copy_file("hello.py", "backup.py")
            test_result("Copy", (Path(tmpdir) / "backup.py").exists())

            # Delete
            result = fs.delete("renamed.txt")
            test_result("Delete", not (Path(tmpdir) / "renamed.txt").exists())

        finally:
            fs_module.FileSystemManager.__init__ = original_init


# =====================================================
# Brain Tests (unit, no API call)
# =====================================================

def test_brain_structure():
    separator("Brain Structure")

    from brain.brain import Brain
    from brain.models import AIModel
    from brain.prompts import SYSTEM_PROMPT, TOOL_AWARE_PROMPT

    # Test AIModel enum
    test_result("AIModel default", bool(AIModel.default()))
    test_result("AIModel for_task", "claude" in AIModel.for_task("coding").lower() or "claude" in AIModel.for_task("coding"))
    test_result("AIModel values", len(list(AIModel)) > 5)

    # Test prompts
    test_result("System prompt exists", len(SYSTEM_PROMPT) > 50)
    test_result("Tool prompt template", "{tool_descriptions}" in TOOL_AWARE_PROMPT)

    # Test Brain initialization (won't call API)
    # Just verify it imports and structure is correct
    test_result("Brain class importable", True)
    test_result("Brain has think method", hasattr(Brain, "think"))
    test_result("Brain has set_tool_executor", hasattr(Brain, "set_tool_executor"))


# =====================================================
# Website Registry Tests
# =====================================================

def test_website_registry():
    separator("Website Registry")

    from browser.website_registry import WebsiteRegistry

    registry = WebsiteRegistry.get_registry()

    # Test core websites
    test_result("Google resolves", registry.resolve("google") is not None)
    test_result("YouTube resolves", registry.resolve("youtube") is not None)
    test_result("GitHub resolves", registry.resolve("github") == "https://github.com")
    test_result("ChatGPT resolves", registry.resolve("chatgpt") == "https://chatgpt.com")

    # Test aliases
    test_result("yt alias", registry.resolve("yt") is not None)
    test_result("gh alias", registry.resolve("gh") == "https://github.com")

    # Test search
    results = registry.search("git")
    test_result("Search works", len(results) > 0)

    # Test list
    all_sites = registry.list_all()
    test_result("Many websites", len(all_sites) > 30)

    # Test add/remove
    registry.add_alias("testsite", "https://test.com")
    test_result("Add alias", registry.resolve("testsite") == "https://test.com")
    registry.remove_alias("testsite")
    test_result("Remove alias", registry.resolve("testsite") is None)


# =====================================================
# Filesystem Extensions Tests
# =====================================================

def test_filesystem_extensions():
    separator("Filesystem Extensions")

    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test files
        test_dir = Path(tmpdir)
        (test_dir / "a.txt").write_text("hello world", encoding="utf-8")
        (test_dir / "b.py").write_text("print('test')", encoding="utf-8")
        (test_dir / "subdir").mkdir()
        (test_dir / "subdir" / "c.txt").write_text("nested file", encoding="utf-8")

        # Test SearchEngine
        from filesystem.search import SearchEngine
        engine = SearchEngine()

        results = engine.search_by_name(str(test_dir), "a.txt")
        test_result("Search by name", len(results) > 0)

        results = engine.search_by_extension(str(test_dir), "py")
        test_result("Search by extension", len(results) > 0)

        results = engine.search_by_content(str(test_dir), "hello")
        test_result("Search by content", len(results) > 0)

        results = engine.search_by_regex(str(test_dir), r"\.txt$")
        test_result("Search by regex", len(results) > 0)

        # Test TrashManager
        from filesystem.trash import TrashManager
        trash = TrashManager(trash_base=str(test_dir))

        trash.trash(str(test_dir / "a.txt"))
        test_result("Trash file", not (test_dir / "a.txt").exists())

        trash_items = trash.list_trash()
        test_result("List trash", len(trash_items) > 0)

        trash.empty_trash()
        test_result("Empty trash", len(trash.list_trash()) == 0)

        # Test FileTemplates
        from filesystem.templates import FileTemplates
        templates = FileTemplates()

        template_list = templates.list_templates()
        test_result("Templates exist", len(template_list) > 0)

        template_content = templates.get_template("python_package")
        test_result("Get template", len(template_content) > 0)


# =====================================================
# Terminal Tests
# =====================================================

def test_terminal():
    separator("Terminal Module")

    from terminal.manager import TerminalManager
    from terminal.command import CommandResult

    # Test CommandResult (use create factory for auto-success)
    result = CommandResult.create(
        command="echo hello",
        stdout="hello\n",
        stderr="",
        return_code=0,
        duration=1.0,
        working_dir="/tmp",
    )
    test_result("CommandResult success", result.success)
    test_result("CommandResult format", "hello" in result.format_output())
    test_result("CommandResult to_dict", "command" in result.to_dict())

    # Test TerminalManager
    manager = TerminalManager()
    result = manager.run("echo 'Qoma OS Test'")
    test_result("Run command", result.success)
    test_result("Command output", "Qoma OS Test" in result.stdout)

    result = manager.run("ls /nonexistent_directory_xyz")
    test_result("Failed command", not result.success)

    # Test EnvironmentManager
    from terminal.environment import EnvironmentManager
    env = EnvironmentManager()
    env.set("QOMA_TEST", "test_value")
    test_result("Environment set", env.get("QOMA_TEST") == "test_value")
    env.unset("QOMA_TEST")
    test_result("Environment unset", env.get("QOMA_TEST") is None)


# =====================================================
# Git Module Tests
# =====================================================

def test_git_module():
    separator("Git Module")

    from git.manager import GitManager

    manager = GitManager()

    # Test is_git_repo
    result = manager.is_git_repo("/tmp")
    test_result("is_git_repo works", isinstance(result, bool))

    # Test status on non-repo
    result = manager.status("/tmp")
    test_result("Status on non-repo", len(result) > 0)  # Will show error

    # Test on actual repo
    repo_path = Path(__file__).resolve().parent.parent
    if manager.is_git_repo(str(repo_path)):
        status = manager.status(str(repo_path))
        test_result("Status on repo", isinstance(status, str))

        branch = manager.get_current_branch(str(repo_path))
        test_result("Get branch", isinstance(branch, str))

        log = manager.log(str(repo_path), 3)
        test_result("Git log", len(log) > 0)


# =====================================================
# Main
# =====================================================

def main():
    print("\n" + "=" * 60)
    print("  QOMA OS — TEST SUITE v0.2.0")
    print("=" * 60)

    tests = [
        test_config,
        test_safety_engine,
        test_task_model,
        test_task_queue,
        test_planner,
        test_tool_system,
        test_memory_system,
        test_filesystem,
        test_brain_structure,
        test_website_registry,
        test_filesystem_extensions,
        test_terminal,
        test_git_module,
    ]

    total_passed = 0
    total_failed = 0

    for test_fn in tests:
        try:
            test_fn()
        except Exception as error:
            print(f"\n  [ERROR] {test_fn.__name__}: {error}")

    print("\n" + "=" * 60)
    print("  TEST SUITE COMPLETE")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()