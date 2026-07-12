"""File and project templates for Qoma OS."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# ------------------------------------------------------------------
# Built-in templates
# ------------------------------------------------------------------

_BUILTIN_TEMPLATES: dict[str, str] = {
    "python_package": (
        "# {package_name}\n\n"
        "__version__ = \"0.1.0\"\n"
    ),
    "python_main": (
        '"""Entry point for {package_name}."""\n\n'
        "import sys\n\n\n"
        "def main() -> int:\n"
        '    print(\"Hello from {package_name}!\")\n'
        "    return 0\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    sys.exit(main())\n"
    ),
    "python_requirements": (
        "# Add your project dependencies below.\n"
        "# Example:\n"
        "# requests>=2.31.0\n"
    ),
    "python_readme": (
        "# {package_name}\n\n"
        "A Python package.\n\n"
        "## Installation\n\n"
        "```bash\n"
        "pip install -r requirements.txt\n"
        "```\n\n"
        "## Usage\n\n"
        "```bash\n"
        "python -m {package_name}\n"
        "```\n"
    ),
    "flask_app": (
        '"""Flask application for {package_name}."""\n\n'
        "from flask import Flask, jsonify\n\n"
        "app = Flask(__name__)\n\n\n"
        "@app.route(\"/api/health\")\n"
        "def health() -> tuple[dict, int]:\n"
        '    return jsonify({{"status": "ok"}}), 200\n\n\n'
        "@app.route(\"/\")\n"
        "def index() -> str:\n"
        '    return "Hello from {package_name}!"\n\n\n'
        "if __name__ == \"__main__\":\n"
        "    app.run(debug=True, host=\"0.0.0.0\", port={port})\n"
    ),
    "flask_requirements": (
        "Flask>=3.0.0\n"
        "gunicorn>=21.2.0\n"
    ),
    "fastapi_app": (
        '"""FastAPI application for {package_name}."""\n\n'
        "from fastapi import FastAPI\n\n"
        "app = FastAPI(title=\"{package_name}\", version=\"0.1.0\")\n\n\n"
        "@app.get(\"/api/health\")\n"
        "async def health() -> dict:\n"
        '    return {{"status": "ok"}}\n\n\n'
        "@app.get(\"/\")\n"
        "async def index() -> dict:\n"
        '    return {{"message": "Hello from {package_name}!"}}\n'
    ),
    "fastapi_requirements": (
        "fastapi>=0.110.0\n"
        "uvicorn[standard]>=0.27.0\n"
    ),
    "nextjs_page": (
        "export default function Home() {\n"
        "  return (\n"
        '    <main className="flex min-h-screen flex-col items-center justify-center p-24">\n'
        '      <h1 className="text-4xl font-bold">{package_name}</h1>\n'
        '      <p className="mt-4 text-lg text-gray-600">Welcome to your Next.js app.</p>\n'
        "    </main>\n"
        "  );\n"
        "}\n"
    ),
    "nextjs_readme": (
        "# {package_name}\n\n"
        "A Next.js application.\n\n"
        "## Getting Started\n\n"
        "```bash\n"
        "npm install\n"
        "npm run dev\n"
        "```\n"
    ),
}

# Project scaffolding definitions: project_type → [(relative_path, template_key), ...]
_PROJECT_STRUCTURES: dict[str, list[tuple[str, str]]] = {
    "python_package": [
        ("{package_name}/__init__.py", "python_package"),
        ("{package_name}/main.py", "python_main"),
        ("requirements.txt", "python_requirements"),
        ("README.md", "python_readme"),
    ],
    "flask_app": [
        ("{package_name}/__init__.py", "flask_app"),
        ("requirements.txt", "flask_requirements"),
        ("README.md", "python_readme"),
    ],
    "fastapi_app": [
        ("{package_name}/main.py", "fastapi_app"),
        ("requirements.txt", "fastapi_requirements"),
        ("README.md", "python_readme"),
    ],
    "nextjs_app": [
        ("src/app/page.tsx", "nextjs_page"),
        ("README.md", "nextjs_readme"),
    ],
}


class FileTemplates:
    """Manage built-in and user-registered file templates.

    Templates use ``{variable}`` placeholders that are filled in via
    ``**kwargs`` when calling ``create_from_template``.
    """

    def __init__(self) -> None:
        self._templates: dict[str, str] = dict(_BUILTIN_TEMPLATES)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def list_templates(self) -> list[str]:
        """Return the names of all registered templates.

        Returns:
            Sorted list of template names.
        """
        return sorted(self._templates.keys())

    def get_template(self, name: str) -> str:
        """Retrieve a template's raw content.

        Args:
            name: Template identifier.

        Returns:
            The template string with placeholders.

        Raises:
            KeyError: If the template does not exist.
        """
        if name not in self._templates:
            raise KeyError(f"Template not found: {name}")
        return self._templates[name]

    def register_template(self, name: str, content: str) -> None:
        """Add or overwrite a user-defined template.

        Args:
            name: Unique template identifier.
            content: Template body with ``{variable}`` placeholders.
        """
        self._templates[name] = content
        logger.info("Registered template: %s", name)

    def create_from_template(
        self,
        template_name: str,
        output_path: str,
        **kwargs: Any,
    ) -> str:
        """Render a template and write it to a file.

        Args:
            template_name: Name of the registered template.
            output_path: Destination file path.
            **kwargs: Values for ``{variable}`` placeholders.

        Returns:
            Absolute path of the created file.

        Raises:
            KeyError: If the template is not registered.
        """
        raw = self.get_template(template_name)
        rendered = raw.format(**kwargs)

        target = Path(output_path).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered, encoding="utf-8")

        logger.info("Created %s from template %s", target, template_name)
        return str(target)

    def create_project_structure(
        self,
        project_type: str,
        path: str,
        **kwargs: Any,
    ) -> list[str]:
        """Scaffold an entire project from a known project type.

        Supported project types: ``python_package``, ``flask_app``,
        ``fastapi_app``, ``nextjs_app``.

        Args:
            project_type: Key from ``_PROJECT_STRUCTURES``.
            path: Root directory for the new project.
            **kwargs: Values forwarded to every template (e.g. package_name).

        Returns:
            List of absolute paths of created files.

        Raises:
            ValueError: If *project_type* is unknown.
        """
        structure = _PROJECT_STRUCTURES.get(project_type)
        if structure is None:
            raise ValueError(
                f"Unknown project type: {project_type}. "
                f"Available: {', '.join(_PROJECT_STRUCTURES)}"
            )

        root = Path(path).resolve()
        created: list[str] = []

        # Provide sensible defaults
        defaults: dict[str, Any] = {"package_name": root.name, "port": 5000}
        defaults.update(kwargs)

        for rel_path, tpl_key in structure:
            rel = rel_path.format(**defaults)
            dest = root / rel
            self.create_from_template(tpl_key, str(dest), **defaults)
            created.append(str(dest))

        logger.info(
            "Scaffolded %s at %s (%d files)", project_type, root, len(created)
        )
        return created