# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Qoma OS Desktop.

Usage:
    pip install pyinstaller
    pyinstaller qoma_os.spec
"""

import os
from pathlib import Path

PROJECT_DIR = os.path.abspath('.')
WORKSPACE_DIR = os.path.join(PROJECT_DIR, 'workspace')
MEMORY_DIR = os.path.join(PROJECT_DIR, 'memory')

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[PROJECT_DIR],
    binaries=[],
    datas=[
        ('.env.example', '.'),
        ('ui/icons/app_icon.svg', 'ui/icons'),
        ('ui/theme.py', 'ui'),
        ('config', 'config'),
        ('brain/prompts.py', 'brain/prompts'),
    ],
    hiddenimports=[
        'ui', 'ui.main_window', 'ui.splash', 'ui.theme',
        'ui.pages', 'ui.pages.chat_page', 'ui.pages.browser_page',
        'ui.pages.files_page', 'ui.pages.memory_page',
        'ui.pages.tools_page', 'ui.pages.settings_page',
        'config', 'config.settings', 'config.constants',
        'brain', 'brain.brain', 'brain.provider', 'brain.models', 'brain.prompts',
        'brain.providers', 'brain.providers.gemini_provider',
        'brain.providers.openai_provider', 'brain.providers.claude_provider',
        'brain.providers.deepseek_provider', 'brain.providers.ollama_provider',
        'brain.providers.openrouter_provider',
        'tools', 'tools.executor', 'tools.registry', 'tools.base',
        'tools.browser_tools', 'tools.filesystem_tools', 'tools.terminal_tools',
        'tools.git_tools', 'tools.memory_tools',
        'agents', 'agents.router', 'agents.planner_agent', 'agents.browser_agent', 'agents.file_agent',
        'tasks', 'tasks.planner', 'tasks.executor', 'tasks.queue', 'tasks.task',
        'browser', 'browser.browser', 'browser.manager', 'browser.actions',
        'browser.registry', 'browser.website_registry', 'browser.history',
        'browser.profiles', 'browser.cookies', 'browser.downloads',
        'browser.error_recovery', 'browser.selectors', 'browser.tabs',
        'filesystem', 'filesystem.manager', 'filesystem.file', 'filesystem.folder',
        'filesystem.operations', 'filesystem.paths', 'filesystem.safety',
        'filesystem.search', 'filesystem.metadata', 'filesystem.templates',
        'filesystem.trash', 'filesystem.watcher',
        'memory', 'memory.memory', 'memory.conversation', 'memory.storage',
        'terminal', 'terminal.manager', 'terminal.command', 'terminal.session',
        'terminal.environment', 'terminal.history',
        'git', 'git.manager',
        'dotenv', 'google', 'openai', 'anthropic', 'ollama',
        'playwright', 'playwright.sync_api',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='QomaOS',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # GUI app, no console window
    icon='ui/icons/app_icon.svg',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='QomaOS',
)