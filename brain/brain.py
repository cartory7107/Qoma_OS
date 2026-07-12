"""Qoma OS Brain — central AI reasoning with tool-calling support."""

import logging
import re
from brain.provider import AIProvider
from brain.prompts import SYSTEM_PROMPT, TOOL_AWARE_PROMPT
from memory.memory import Memory
from config.settings import MAX_CONVERSATION_MESSAGES

logger = logging.getLogger(__name__)


class Brain:
    """Central AI reasoning engine.

    The Brain connects the AI provider with memory and optional tools.
    It can operate in two modes:
    - Direct chat (no tools)
    - Tool-aware mode (parses TOOL_CALL responses and executes them)

    Usage:
        brain = Brain()
        response = brain.think("Open YouTube")
    """

    def __init__(self, tool_executor=None):
        """Initialize the Brain.

        Args:
            tool_executor: Optional ToolExecutor for tool-calling mode.
        """
        self.provider = AIProvider()
        self.memory = Memory()
        self.tool_executor = tool_executor
        self._max_tool_rounds = 5

    def think(self, task: str) -> str:
        """Process a user task and return a response.

        Args:
            task: The user's natural language input.

        Returns:
            AI response text.
        """
        self.memory.save_user_message(task)

        messages = self._build_messages(task)

        if self.tool_executor:
            answer = self._think_with_tools(messages)
        else:
            answer = self._think_direct(messages)

        self.memory.save_ai_message(answer)
        return answer

    def _build_messages(self, task: str) -> list[dict]:
        """Build the message list for the AI provider.

        Args:
            task: Current user input.

        Returns:
            List of message dicts.
        """
        system_prompt = SYSTEM_PROMPT

        if self.tool_executor:
            tool_descriptions = self.tool_executor.get_tool_descriptions()
            system_prompt = TOOL_AWARE_PROMPT.format(
                tool_descriptions=tool_descriptions
            )

        messages = [{"role": "system", "content": system_prompt}]

        # Add conversation history with limit
        history = self.memory.get_messages(limit=MAX_CONVERSATION_MESSAGES - 2)
        messages.extend(history)

        return messages

    def _think_direct(self, messages: list[dict]) -> str:
        """Standard chat without tools.

        Args:
            messages: Complete message list.

        Returns:
            AI response text.
        """
        try:
            return self.provider.chat(messages)
        except Exception as error:
            logger.error("Brain error: %s", error)
            return f"Sorry, I encountered an error: {error}"

    def _think_with_tools(self, messages: list[dict]) -> str:
        """Chat with tool-calling support.

        Parses TOOL_CALL responses, executes tools, and feeds
        results back to the AI for up to N rounds.

        Args:
            messages: Complete message list.

        Returns:
            Final AI response text.
        """
        round_count = 0

        while round_count < self._max_tool_rounds:
            round_count += 1

            try:
                response = self.provider.chat(messages)
            except Exception as error:
                return f"AI error: {error}"

            messages.append({"role": "assistant", "content": response})

            # Check for tool calls in the response
            tool_calls = self._parse_tool_calls(response)

            if not tool_calls:
                return response

            # Execute each tool call and collect results
            tool_results = []

            for tool_name, params in tool_calls:
                result = self.tool_executor.execute(tool_name, **params)
                tool_results.append(f"[{tool_name}] {result}")

                logger.info(
                    "Tool call: %s(%s) -> %s",
                    tool_name,
                    params,
                    result[:100]
                )

            # Feed tool results back to the AI
            combined_results = "\n\n".join(tool_results)
            messages.append({
                "role": "user",
                "content": f"Tool Results:\n{combined_results}\n\nContinue based on these results."
            })

        # Max rounds reached
        return response + "\n\n[Reached maximum tool-calling rounds.]"

    def _parse_tool_calls(self, text: str) -> list[tuple[str, dict]]:
        """Parse TOOL_CALL directives from AI response.

        Expected format:
            TOOL_CALL: tool_name|param1=value1|param2=value2

        Args:
            text: AI response text.

        Returns:
            List of (tool_name, params_dict) tuples.
        """
        pattern = r"TOOL_CALL:\s*(\w+)\|(.+)"
        calls = []

        for match in re.finditer(pattern, text, re.MULTILINE):
            tool_name = match.group(1).strip()
            param_string = match.group(2).strip()

            params = self._parse_params(param_string)
            calls.append((tool_name, params))

        return calls

    def _parse_params(self, param_string: str) -> dict:
        """Parse parameter string into a dict.

        Format: key1=value1|key2=value2
        Handles quoted values for content with special characters.

        Args:
            param_string: Parameter string.

        Returns:
            Dict of parameter name -> value.
        """
        params = {}

        # Split by | but respect quoted strings
        parts = re.split(r'\|(?=(?:[^"]*"[^"]*")*[^"]*$)', param_string)

        for part in parts:
            if "=" not in part:
                continue

            key, value = part.split("=", 1)
            key = key.strip()
            value = value.strip()

            # Remove surrounding quotes
            if (value.startswith('"') and value.endswith('"')) or \
               (value.startswith("'") and value.endswith("'")):
                value = value[1:-1]

            # Convert numeric values
            try:
                value = int(value)
            except ValueError:
                try:
                    value = float(value)
                except ValueError:
                    pass

            params[key] = value

        return params

    def set_tool_executor(self, executor) -> None:
        """Set or replace the tool executor.

        Args:
            executor: ToolExecutor instance.
        """
        self.tool_executor = executor
        logger.info("Tool executor set with %d tools.", executor.count())