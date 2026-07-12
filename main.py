"""Qoma OS — AI Operating System Main Entry Point.

Supports two launch modes:
  python main.py          → Desktop GUI (PySide6)
  python main.py --cli    → Terminal REPL (original behavior)

The Brain uses tool-calling support with 34 registered tools.
"""

import logging
import sys
import os

# Ensure the project root is in sys.path for all imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Ensure bundled EGL libraries (from Playwright) are findable by Qt/PySide6
_local_lib = os.path.join(os.path.expanduser("~"), ".local", "lib")
if os.path.isdir(_local_lib) and _local_lib not in os.environ.get("LD_LIBRARY_PATH", ""):
    os.environ["LD_LIBRARY_PATH"] = _local_lib + os.pathsep + os.environ.get("LD_LIBRARY_PATH", "")

from config.settings import validate_settings, LOG_LEVEL
from config.constants import APP_NAME, VERSION

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def _run_cli():
    """Start the Qoma OS interactive REPL (terminal mode)."""

    # Validate configuration
    warnings = validate_settings()
    for warning in warnings:
        print(f"[CONFIG WARNING] {warning}")

    # Initialize core components
    from tools import create_tool_executor
    from brain.brain import Brain

    tool_executor = create_tool_executor()
    brain = Brain(tool_executor=tool_executor)

    # Display welcome
    print("=" * 50)
    print(f"  {APP_NAME} v{VERSION}")
    print(f"  Provider: {tool_executor.registry.tools and 'Tool-Enabled'}")
    print(f"  Tools: {tool_executor.count()}")
    print("=" * 50)
    print("\nCommands: type naturally or 'exit' to quit.\n")

    # REPL loop
    while True:
        try:
            task = input("\nYou > ")

            if not task.strip():
                continue

            if task.lower().strip() in ("exit", "quit", "q"):
                print("\nGoodbye!")
                break

            if task.lower().strip() == "tools":
                tools = tool_executor.list_tools()
                print(f"\nAvailable tools ({len(tools)}):")
                for t in tools:
                    print(f"  - {t}")
                continue

            if task.lower().strip() == "clear":
                brain.memory.clear()
                print("Conversation cleared.")
                continue

            answer = brain.think(task)
            print(f"\nQoma > {answer}")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break

        except Exception as error:
            logger.error("Unexpected error: %s", error, exc_info=True)
            print(f"\n[Error] {error}")
            continue


def _run_desktop():
    """Start the Qoma OS Desktop GUI (PySide6)."""
    try:
        from ui.main_window import run_desktop
        run_desktop()
    except ImportError as e:
        logger.error("PySide6 not available: %s", e)
        print(
            "\n[Desktop Mode] PySide6 is required for the desktop interface.\n"
            "Install it with:  pip install PySide6\n"
            "Or use CLI mode:  python main.py --cli\n"
        )
        sys.exit(1)


def main():
    """Detect launch mode and start Qoma OS."""
    # --cli flag → terminal REPL
    if "--cli" in sys.argv:
        _run_cli()
        return

    # If no DISPLAY and not in an interactive environment, fall back to CLI
    if "--no-gui" in sys.argv:
        _run_cli()
        return

    # Default: try desktop GUI
    _run_desktop()


if __name__ == "__main__":
    main()