APP_NAME = "Qoma OS"

VERSION = "0.2.0"

AUTHOR = "Cartory"

DEFAULT_MODEL = "gemini-2.0-flash"

# =====================================================
# Supported AI Providers
# =====================================================

SUPPORTED_PROVIDERS = [
    "gemini",
    "openai",
    "claude",
    "deepseek",
    "ollama",
    "openrouter",
]

# =====================================================
# Browser Modes
# =====================================================

BROWSER_MODE_TEMPORARY = "temporary"
BROWSER_MODE_PERSISTENT = "persistent"
BROWSER_MODE_USER_PROFILE = "user_profile"

# =====================================================
# Memory Layer Types
# =====================================================

MEMORY_SHORT_TERM = "short_term"
MEMORY_WORKING = "working"
MEMORY_LONG_TERM = "long_term"
MEMORY_PREFERENCE = "preference"
MEMORY_SESSION = "session"

# =====================================================
# Task Types
# =====================================================

TASK_CHAT = "chat"
TASK_BROWSER = "browser"
TASK_FILESYSTEM = "filesystem"
TASK_TERMINAL = "terminal"
TASK_GIT = "git"
TASK_TOOL = "tool"

# =====================================================
# Limits
# =====================================================

MAX_CONTEXT_MESSAGES = 50
MAX_TOOL_RETRIES = 3
MAX_TASK_RETRIES = 2
COMMAND_TIMEOUT_SECONDS = 300