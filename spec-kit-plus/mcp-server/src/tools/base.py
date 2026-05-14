"""
Base classes and utilities for MCP tool handlers.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from mcp_server.server import ToolParameter


@dataclass
class ToolContext:
    """Context passed to tool handlers during execution."""

    learner_id: Optional[str]
    request_id: str
    api_base_url: str
    session_id: Optional[str] = None
    user_preferences: Optional[Dict[str, Any]] = None


class ToolHandler(ABC):
    """Abstract base class for all MCP tool handlers.

    Tool handlers implement specific capabilities of the Course Companion platform.
    Each handler is responsible for a specific domain of functionality, such as
    retrieving course content, tracking progress, or generating quizzes.

    Subclasses must implement the abstract properties and methods to define
    their tool's schema and behavior.
    """

    @property
    @abstractmethod
    def tool_name(self) -> str:
        """Return the unique name of this tool.

        The tool name is used as the identifier for tool calls and must be
        unique across all registered tools. Typically follows snake_case naming.
        """
        pass

    @property
    @abstractmethod
    def tool_description(self) -> str:
        """Return a human-readable description of this tool.

        The description should explain what the tool does, when to use it,
        and what information it returns. This is used by LLM clients to
        understand when to invoke the tool.
        """
        pass

    @property
    @abstractmethod
    def parameters_schema(self) -> Dict[str, ToolParameter]:
        """Return the parameters schema for this tool.

        Returns a dictionary mapping parameter names to ToolParameter objects.
        Each parameter defines its type, description, and whether it's required.
        """
        pass

    @abstractmethod
    async def handle(
        self,
        parameters: Dict[str, Any],
        context: ToolContext,
    ) -> Dict[str, Any]:
        """Execute the tool with the given parameters and context.

        Args:
            parameters: A dictionary of parameters provided by the caller.
            context: The tool context containing learner and request information.

        Returns:
            A dictionary containing the tool's result. The specific structure
            depends on the tool's purpose and is documented with each handler.

        Raises:
            ToolExecutionError: If the tool fails to execute properly.
        """
        pass

    def validate_parameters(self, parameters: Dict[str, Any]) -> None:
        """Validate that required parameters are present and correctly typed.

        Args:
            parameters: The parameters to validate.

        Raises:
            ValueError: If validation fails.
        """
        for param_name, param_def in self.parameters_schema.items():
            if param_def.required and param_name not in parameters:
                raise ValueError(f"Missing required parameter: {param_name}")

            if param_name in parameters:
                value = parameters[param_name]
                expected_type = param_def.type

                # Type validation
                if expected_type == "string" and not isinstance(value, str):
                    raise ValueError(f"Parameter '{param_name}' must be a string")
                elif expected_type == "integer" and not isinstance(value, int):
                    raise ValueError(f"Parameter '{param_name}' must be an integer")
                elif expected_type == "number" and not isinstance(value, (int, float)):
                    raise ValueError(f"Parameter '{param_name}' must be a number")
                elif expected_type == "boolean" and not isinstance(value, bool):
                    raise ValueError(f"Parameter '{param_name}' must be a boolean")
                elif expected_type == "array" and not isinstance(value, list):
                    raise ValueError(f"Parameter '{param_name}' must be an array")
                elif expected_type == "object" and not isinstance(value, dict):
                    raise ValueError(f"Parameter '{param_name}' must be an object")

                # Enum validation
                if param_def.enum_values and value not in param_def.enum_values:
                    raise ValueError(
                        f"Parameter '{param_name}' must be one of: {param_def.enum_values}"
                    )


class ToolExecutionError(Exception):
    """Raised when a tool fails to execute properly."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class APIError(ToolExecutionError):
    """Raised when an API call fails."""

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        response_body: Optional[str] = None,
    ):
        details = {}
        if status_code is not None:
            details["status_code"] = status_code
        if response_body:
            details["response_body"] = response_body

        super().__init__(message, details)
        self.status_code = status_code
        self.response_body = response_body


def make_optional(param: ToolParameter) -> ToolParameter:
    """Convert a required parameter to optional."""
    return ToolParameter(
        name=param.name,
        description=param.description,
        type=param.type,
        required=False,
        enum_values=param.enum_values,
    )


def make_required(param: ToolParameter) -> ToolParameter:
    """Convert an optional parameter to required."""
    return ToolParameter(
        name=param.name,
        description=param.description,
        type=param.type,
        required=True,
        enum_values=param.enum_values,
    )


def string_param(
    name: str,
    description: str,
    required: bool = False,
    enum_values: Optional[List[str]] = None,
) -> ToolParameter:
    """Create a string parameter."""
    return ToolParameter(
        name=name,
        description=description,
        type="string",
        required=required,
        enum_values=enum_values,
    )


def integer_param(
    name: str,
    description: str,
    required: bool = False,
) -> ToolParameter:
    """Create an integer parameter."""
    return ToolParameter(
        name=name,
        description=description,
        type="integer",
        required=required,
    )


def number_param(
    name: str,
    description: str,
    required: bool = False,
) -> ToolParameter:
    """Create a number parameter."""
    return ToolParameter(
        name=name,
        description=description,
        type="number",
        required=required,
    )


def boolean_param(
    name: str,
    description: str,
    required: bool = False,
) -> ToolParameter:
    """Create a boolean parameter."""
    return ToolParameter(
        name=name,
        description=description,
        type="boolean",
        required=required,
    )


def array_param(
    name: str,
    description: str,
    required: bool = False,
) -> ToolParameter:
    """Create an array parameter."""
    return ToolParameter(
        name=name,
        description=description,
        type="array",
        required=required,
    )


def object_param(
    name: str,
    description: str,
    required: bool = False,
) -> ToolParameter:
    """Create an object parameter."""
    return ToolParameter(
        name=name,
        description=description,
        type="object",
        required=required,
    )
