import logging
import os
from pathlib import Path

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

load_dotenv()

# =====================================================
# AI Provider Configuration
# =====================================================

AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini").lower().strip()

MODEL = os.getenv("MODEL", "gemini-2.0-flash")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY", "")

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# =====================================================
# Browser Configuration
# =====================================================

BROWSER_TYPE = os.getenv("BROWSER_TYPE", "chromium").lower().strip()

BROWSER_HEADLESS = os.getenv("BROWSER_HEADLESS", "false").lower() == "true"

BROWSER_MODE = os.getenv("BROWSER_MODE", "temporary").lower().strip()

CHROME_PROFILE_PATH = os.getenv("CHROME_PROFILE_PATH", "")

# =====================================================
# Memory Configuration
# =====================================================

MAX_CONVERSATION_MESSAGES = int(os.getenv("MAX_CONVERSATION_MESSAGES", "50"))

MEMORY_DIR = Path(os.getenv("MEMORY_DIR", "memory"))

# =====================================================
# Workspace Configuration
# =====================================================

WORKSPACE_DIR = Path(os.getenv("WORKSPACE_DIR", "workspace"))

# =====================================================
# Logging
# =====================================================

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()


def validate_settings() -> list[str]:
    """Validate required settings and return list of warnings."""
    warnings = []

    if AI_PROVIDER == "gemini" and not GEMINI_API_KEY:
        warnings.append("GEMINI_API_KEY is not set.")

    if AI_PROVIDER == "openai" and not OPENAI_API_KEY:
        warnings.append("OPENAI_API_KEY is not set.")

    if AI_PROVIDER == "claude" and not CLAUDE_API_KEY:
        warnings.append("CLAUDE_API_KEY is not set.")

    valid_providers = {"gemini", "openai", "claude", "deepseek", "ollama", "openrouter"}
    if AI_PROVIDER not in valid_providers:
        warnings.append(
            f"Unknown AI_PROVIDER '{AI_PROVIDER}'. "
            f"Valid: {', '.join(sorted(valid_providers))}"
        )

    valid_modes = {"temporary", "persistent", "user_profile"}
    if BROWSER_MODE not in valid_modes:
        warnings.append(
            f"Unknown BROWSER_MODE '{BROWSER_MODE}'. "
            f"Valid: {', '.join(sorted(valid_modes))}"
        )

    for warning in warnings:
        logger.warning("Config: %s", warning)

    return warnings