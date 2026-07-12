"""Enhanced Tool base class with parameter schema support."""

import logging
from abc import ABC, abstractmethod
from typing import Any

logger = logging.getLogger(__name__)


class ToolParameter:
    """Describes a single parameter for a tool.

    Args:
        name: Parameter name.
        param_type: Expected type (str, int, float, bool).
        description: Human-readable description.
        required: Whether this parameter must be provided.
        default: Default value if not provided.
    """

    def __init__(
        self,
        name: str,
        param_type: type = str,
        description: str = "",
        required: bool = True,
        default: Any = None,
    ):
        self.name = name
        self.param_type = param_type
        self.description = description
        self.required = required
        self.default = default

    def to_dict(self) -> dict:
        """Return parameter description as a dict."""
        return {
            "name": self.name,
            "type": self.param_type.__name__,
            "description": self.description,
            "required": self.required,
            "default": self.default,
        }


class Tool(ABC):
    """Abstract base class for all Qoma OS tools.

    Every tool must define:
        - name: Unique tool identifier
        - description: What the tool does
        - parameters: List of ToolParameter objects
        - execute(): The actual implementation
    """

    name: str = "base_tool"
    description: str = "Base tool class."
    parameters: list[ToolParameter] = []

    @abstractmethod
    def execute(self, **kwargs) -> str:
        """Execute the tool with given parameters.

        Args:
            **kwargs: Parameter values keyed by parameter name.

        Returns:
            Result description string.
        """
        ...

    def validate(self, **kwargs) -> tuple[bool, str]:
        """Validate input parameters before execution.

        Returns:
            Tuple of (is_valid, error_message).
        """
        for param in self.parameters:
            if param.name not in kwargs:
                if param.required and param.default is None:
                    return False, f"Missing required parameter: {param.name}"
                kwargs[param.name] = param.default

            value = kwargs.get(param.name)
            if value is not None and not isinstance(value, param.param_type):
                try:
                    kwargs[param.name] = param.param_type(value)
                except (ValueError, TypeError):
                    return False, (
                        f"Parameter '{param.name}' expects "
                        f"{param.param_type.__name__}, got {type(value).__name__}"
                    )

        return True, ""

    def get_description(self) -> str:
        """Return a formatted description for prompt injection."""
        param_lines = []
        for p in self.parameters:
            req = "required" if p.required else f"optional (default: {p.default})"
            param_lines.append(f"  - {p.name} ({p.param_type.__name__}, {req}): {p.description}")

        params_text = "\n".join(param_lines) if param_lines else "  (no parameters)"

        return f"{self.name}: {self.description}\n  Parameters:\n{params_text}"

    def safe_execute(self, **kwargs) -> str:
        """Validate parameters then execute.

        Returns:
            Execution result or error message.
        """
        valid, error = self.validate(**kwargs)

        if not valid:
            logger.warning("Tool %s validation failed: %s", self.name, error)
            return f"Error: {error}"

        try:
            result = self.execute(**kwargs)
            logger.info("Tool %s executed successfully.", self.name)
            return result
        except Exception as error:
            logger.error("Tool %s execution error: %s", self.name, error)
            return f"Tool error ({self.name}): {error}"