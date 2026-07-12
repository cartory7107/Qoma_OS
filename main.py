"""Qoma OS — AI Operating System Main Entry Point.

This is the primary interface. It creates a Brain with tool-calling
support and runs an interactive REPL loop.

The Brain uses a Planner for command routing and an Executor for
task execution. Tools are registered for AI-driven function calling.
"""

import logging
import sys

from config.settings import validate_settings, LOG_LEVEL
from config.constants import APP_NAME, VERSION

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def main():
    """Start the Qoma OS interactive REPL."""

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


if __name__ == "__main__":
    main()