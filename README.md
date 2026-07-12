# Qoma OS

**AI Operating System** by Cartory

> A modular, production-grade AI assistant capable of interacting with browsers, files, memory, terminals, AI models, Git, and more.

## Version 0.2.0

---

## Architecture

```
main.py
  └── Brain (AI reasoning + tool calling)
        ├── AI Provider (Gemini / OpenAI / Claude / DeepSeek / Ollama / OpenRouter)
        ├── Memory (conversation + working + long-term + preferences)
        └── Tool Executor
              ├── Browser Tools (open, search, click, type, screenshot)
              ├── Filesystem Tools (CRUD, search, metadata)
              ├── Terminal Tools (run commands)
              ├── Git Tools (init, commit, push, pull, branch)
              └── Memory Tools (remember, recall, preferences)
```

## Project Structure

```
Qoma OS/
├── main.py                    # Entry point — interactive REPL
├── brain/                     # AI reasoning engine
│   ├── brain.py               # Central Brain with tool-calling
│   ├── provider.py            # Multi-provider factory
│   ├── models.py              # Model definitions & routing
│   ├── prompts.py             # System prompts
│   └── providers/             # Individual AI providers
│       ├── gemini_provider.py
│       ├── openai_provider.py
│       ├── claude_provider.py
│       ├── deepseek_provider.py
│       ├── ollama_provider.py
│       └── openrouter_provider.py
├── browser/                   # Browser automation
│   ├── browser.py             # Core Playwright wrapper
│   ├── manager.py             # Lazy-init browser manager
│   ├── actions.py             # High-level browser actions
│   ├── registry.py            # Website name → URL mapping
│   ├── profiles.py            # Chrome profile management
│   ├── tabs.py                # Tab management
│   ├── cookies.py             # Cookie management
│   ├── downloads.py           # Download manager
│   ├── history.py             # Browse history tracking
│   ├── website_registry.py    # 50+ website aliases
│   └── error_recovery.py      # Page crash/timeout recovery
├── filesystem/                # File operations
│   ├── manager.py             # Facade for all filesystem ops
│   ├── file.py                # File engine
│   ├── folder.py              # Folder engine
│   ├── operations.py          # Copy, move, rename, search
│   ├── paths.py               # Path utilities
│   ├── safety.py              # Safety validation + delete
│   ├── metadata.py            # File metadata
│   ├── search.py              # Advanced search engine
│   ├── watcher.py             # File system watcher
│   ├── trash.py               # Safe trash/recycle
│   └── templates.py           # Project scaffolding templates
├── memory/                    # Memory system
│   ├── memory.py              # Multi-layer memory manager
│   ├── conversation.py        # Conversation history
│   └── storage.py             # JSON persistence
├── terminal/                  # Terminal/shell
│   ├── manager.py             # Command execution manager
│   ├── command.py             # Command result model
│   ├── session.py             # Long-running process sessions
│   ├── history.py             # Command history
│   └── environment.py         # Environment variable manager
├── git/                       # Git operations
│   └── manager.py             # High-level Git wrapper
├── tools/                     # Tool system
│   ├── base.py                # Abstract Tool + ToolParameter
│   ├── registry.py            # Tool registration
│   ├── executor.py            # Tool execution
│   ├── browser_tools.py       # Browser tool implementations
│   ├── filesystem_tools.py    # Filesystem tool implementations
│   ├── terminal_tools.py      # Terminal tool implementations
│   ├── git_tools.py           # Git tool implementations
│   └── memory_tools.py        # Memory tool implementations
├── agents/                    # Intelligent agents
│   ├── router.py              # Command → agent routing
│   ├── browser_agent.py       # Browser intelligence
│   ├── file_agent.py          # File operations intelligence
│   └── planner_agent.py       # Task planning
├── tasks/                     # Task pipeline
│   ├── task.py                # Task model with status tracking
│   ├── planner.py             # Natural language → tasks
│   ├── executor.py            # Task execution + agent delegation
│   └── queue.py               # Priority task queue
├── config/                    # Configuration
│   ├── settings.py            # Environment-based settings
│   └── constants.py           # App constants
├── tests/                     # Test suite
│   └── test_suite.py          # Comprehensive unit tests
├── workspace/                 # User workspace
└── requirements.txt
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Run

```bash
python main.py
```

## Supported AI Providers

| Provider | Env Variable | Models |
|----------|-------------|--------|
| Google Gemini | `GEMINI_API_KEY` | gemini-2.0-flash, gemini-2.0-pro |
| OpenAI | `OPENAI_API_KEY` | gpt-4o, gpt-4o-mini |
| Anthropic Claude | `CLAUDE_API_KEY` | claude-sonnet-4, claude-opus-4 |
| DeepSeek | `DEEPSEEK_API_KEY` | deepseek-chat, deepseek-reasoner |
| Ollama (local) | `OLLAMA_BASE_URL` | llama3, mistral, codellama |
| OpenRouter | `OPENROUTER_API_KEY` | Any model via OpenRouter |

## Capabilities

### Browser
- Open websites by name or URL
- Search Google, YouTube
- Click, type, navigate, screenshot
- Tab management, cookies, downloads
- 50+ website aliases (youtube, yt, gh, etc.)
- Page error recovery

### Filesystem
- Create, read, write, append, delete files
- Create, list folders
- Copy, move, rename
- Search by name, content, regex, extension, size
- File metadata, safe trash/recycle
- Project templates (Python, Flask, FastAPI, Next.js)

### Terminal
- Execute shell commands
- Timeout support
- Long-running process sessions
- Command history
- Environment variable management

### Git
- init, status, add, commit, push, pull
- branch (list, create, checkout, delete)
- diff, log
- Works with any local repository

### Memory
- Conversation history with auto-trimming
- Working memory (session state)
- Long-term memory (persistent facts)
- User preferences

### Tool System
- 25+ built-in tools
- AI-driven tool calling
- Extensible via Tool base class
- Parameter validation

## Running Tests

```bash
python -m tests.test_suite
```

## Engineering Principles

- Object-Oriented with Single Responsibility
- Files under 300 lines
- Type hints throughout
- Logging over print statements
- Configuration over hardcoding
- Graceful error handling
- Backward compatibility
- Never rewrite — always extend

## License

MIT