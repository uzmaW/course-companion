"""
MCP Server implementation for Course Companion.
"""

import asyncio
import json
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set

import httpx
from jose import JWTError, jwt
from pydantic import BaseModel, Field
import structlog

from mcp_server.context7_client import Context7Client

log = structlog.get_logger()


class TransportType(str, Enum):
    """Supported transport types for the MCP server."""

    STDIO = "stdio"
    HTTP = "http"
    WEBSOCKET = "websocket"


class ToolParameter(BaseModel):
    """Schema for a tool parameter."""

    name: str
    description: str
    type: str = "string"
    required: bool = False
    enum_values: Optional[List[str]] = None


class Tool(BaseModel):
    """Schema for an MCP tool."""

    name: str
    description: str
    parameters: Dict[str, ToolParameter]
    handler: Callable = field(exclude=True)


class RateLimiter:
    """Rate limiter for tool calls."""

    def __init__(self, requests_per_minute: int = 60, tool_calls_per_hour: int = 100):
        self.requests_per_minute = requests_per_minute
        self.tool_calls_per_hour = tool_calls_per_hour
        self.request_timestamps: List[datetime] = []
        self.tool_timestamps: List[datetime] = []
        self._lock = asyncio.Lock()

    async def check_rate_limit(self, tool_name: Optional[str] = None) -> bool:
        """Check if a request is within rate limits."""
        async with self._lock:
            now = datetime.now()

            # Clean up old timestamps
            minute_ago = now.timestamp() - 60
            hour_ago = now.timestamp() - 3600

            self.request_timestamps = [ts for ts in self.request_timestamps if ts.timestamp() > minute_ago]
            self.tool_timestamps = [ts for ts in self.tool_timestamps if ts.timestamp() > hour_ago]

            # Check request limit
            if len(self.request_timestamps) >= self.requests_per_minute:
                log.warning("Rate limit exceeded", tool=tool_name)
                return False

            # Record this request
            self.request_timestamps.append(now)
            if tool_name:
                self.tool_timestamps.append(now)

            return True


class AuthHandler:
    """Handles JWT authentication for MCP requests."""

    def __init__(self, secret: str, disabled: bool = False):
        self.secret = secret
        self.disabled = disabled
        self.allowed_tools: Dict[str, Set[str]] = {}

    async def validate_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Validate a JWT token and return its claims."""
        if self.disabled:
            return {"sub": "anonymous", "permissions": ["*"]}

        if not token:
            return None

        try:
            claims = jwt.decode(token, self.secret, algorithms=["HS256"])
            return claims
        except JWTError:
            log.warning("Invalid JWT token")
            return None

    async def check_permission(self, claims: Dict[str, Any], tool_name: str) -> bool:
        """Check if the token grants permission for a tool."""
        if self.disabled:
            return True

        permissions = claims.get("permissions", [])
        return "*" in permissions or tool_name in permissions


@dataclass
class ToolCall:
    """Represents a tool call request."""

    tool_name: str
    parameters: Dict[str, Any]
    request_id: str
    learner_id: Optional[str] = None


@dataclass
class ToolResult:
    """Represents the result of a tool call."""

    success: bool
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_time_ms: float = 0.0


class ToolHandler(ABC):
    """Abstract base class for tool handlers."""

    @abstractmethod
    async def handle(self, parameters: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a tool call with the given parameters and context."""
        pass

    @property
    @abstractmethod
    def tool_name(self) -> str:
        """Return the name of the tool this handler implements."""
        pass

    @property
    @abstractmethod
    def tool_description(self) -> str:
        """Return the description of the tool."""
        pass

    @property
    @abstractmethod
    def parameters_schema(self) -> Dict[str, ToolParameter]:
        """Return the parameters schema for the tool."""
        pass


class MCPServer:
    """Main MCP Server implementation."""

    def __init__(
        self,
        host: str = "0.0.0.0",
        port: int = 8080,
        transport: TransportType = TransportType.HTTP,
        auth_disabled: bool = False,
    ):
        self.host = host
        self.port = port
        self.transport = transport
        self.auth_disabled = auth_disabled

        self.tools: Dict[str, ToolHandler] = {}
        self.rate_limiter = RateLimiter()
        self.http_client = httpx.AsyncClient(timeout=30.0)
        self.context7_client: Optional[Context7Client] = None

        self.jwt_secret = ""
        self.running = False

        log.info("MCP Server initialized", host=host, port=port, transport=transport.value)

    def configure(self, jwt_secret: str, api_base_url: str, context7_host: Optional[str] = None) -> None:
        """Configure the server with required services."""
        self.jwt_secret = jwt_secret
        self.context7_client = Context7Client(context7_host) if context7_host else None
        log.info("MCP Server configured", api_base_url=api_base_url, context7=bool(context7_host))

    def register_tool(self, handler: ToolHandler) -> None:
        """Register a tool handler with the server."""
        self.tools[handler.tool_name] = handler
        log.info("Tool registered", tool=handler.tool_name)

    def get_tool_schema(self, name: str) -> Optional[Dict[str, Any]]:
        """Get the schema for a specific tool."""
        handler = self.tools.get(name)
        if not handler:
            return None

        return {
            "name": handler.tool_name,
            "description": handler.tool_description,
            "parameters": {
                param_name: param.model_dump() for param_name, param in handler.parameters_schema.items()
            },
        }

    async def handle_tool_call(self, call: ToolCall) -> ToolResult:
        """Handle a single tool call."""
        start_time = asyncio.get_event_loop().time()

        # Check rate limit
        if not await self.rate_limiter.check_rate_limit(call.tool_name):
            return ToolResult(
                success=False,
                error="Rate limit exceeded. Please try again later.",
            )

        # Get the handler
        handler = self.tools.get(call.tool_name)
        if not handler:
            return ToolResult(
                success=False,
                error=f"Unknown tool: {call.tool_name}",
            )

        # Validate parameters
        params = call.parameters
        schema = handler.parameters_schema

        for param_name, param_def in schema.items():
            if param_def.required and param_name not in params:
                return ToolResult(
                    success=False,
                    error=f"Missing required parameter: {param_name}",
                )

        # Build context
        context = {
            "learner_id": call.learner_id,
            "request_id": call.request_id,
            "api_base_url": self.jwt_secret,  # Would use proper config in production
        }

        # Execute the handler
        try:
            result = await handler.handle(params, context)
            execution_time = (asyncio.get_event_loop().time() - start_time) * 1000

            log.info(
                "Tool executed",
                tool=call.tool_name,
                execution_time_ms=execution_time,
                success=True,
            )

            return ToolResult(
                success=True,
                result=result,
                execution_time_ms=execution_time,
            )
        except Exception as e:
            execution_time = (asyncio.get_event_loop().time() - start_time) * 1000
            log.error(
                "Tool execution failed",
                tool=call.tool_name,
                error=str(e),
                exc_info=True,
            )

            return ToolResult(
                success=False,
                error=str(e),
                execution_time_ms=execution_time,
            )

    async def list_tools(self) -> List[Dict[str, Any]]:
        """List all registered tools."""
        return [self.get_tool_schema(name) for name in self.tools]

    async def handle_message(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Handle an incoming MCP message."""
        message_type = message.get("type")

        if message_type == "list_tools":
            tools = await self.list_tools()
            return {"type": "tools_list", "tools": tools}

        elif message_type == "call_tool":
            call = ToolCall(
                tool_name=message["tool"],
                parameters=message.get("parameters", {}),
                request_id=message.get("request_id", ""),
                learner_id=message.get("learner_id"),
            )
            result = await self.handle_tool_call(call)
            return {
                "type": "tool_result",
                "request_id": call.request_id,
                "success": result.success,
                "result": result.result,
                "error": result.error,
                "execution_time_ms": result.execution_time_ms,
            }

        elif message_type == "ping":
            return {"type": "pong"}

        else:
            return {"type": "error", "error": f"Unknown message type: {message_type}"}

    async def run(self) -> None:
        """Run the MCP server."""
        self.running = True

        if self.transport == TransportType.STDIO:
            await self._run_stdio()
        elif self.transport == TransportType.WEBSOCKET:
            await self._run_websocket()
        else:
            await self._run_http()

    async def _run_stdio(self) -> None:
        """Run the server with stdio transport."""
        log.info("Starting MCP server with stdio transport")

        reader = asyncio.StreamReader()
        writer = asyncio.StreamWriter(sys.stdin, reader)

        while self.running:
            try:
                line = await reader.readline()
                if not line:
                    break

                message = json.loads(line.decode())
                response = await self.handle_message(message)
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()
            except json.JSONDecodeError as e:
                log.error("Invalid JSON message", error=str(e))
            except Exception as e:
                log.error("Error handling message", error=str(e), exc_info=True)

    async def _run_http(self) -> None:
        """Run the server with HTTP transport."""
        import uvicorn

        config = uvicorn.Config(self, host=self.host, port=self.port, log_level="info")
        server = uvicorn.Server(config)
        await server.serve()

    async def __call__(self, scope, receive, send):
        """ASGI application for HTTP transport."""
        if scope["type"] != "http":
            return

        path = scope["path"]
        method = scope["method"]

        if method == "GET" and path == "/health":
            await self._health_check(send)
        elif method == "GET" and path == "/metrics":
            await self._metrics_check(send)
        elif method == "GET" and path == "/tools":
            await self._list_tools(send)
        elif method == "POST" and path == "/call":
            await self._call_tool(scope, receive, send)
        elif method == "OPTIONS":
            await self._cors_preflight(send)
        else:
            await self._not_found(send)

    async def _health_check(self, send) -> None:
        """Health check endpoint."""
        await self._send_json(
            send,
            200,
            {"status": "healthy", "timestamp": datetime.now().isoformat()},
        )

    async def _metrics_check(self, send) -> None:
        """Metrics endpoint (Prometheus format)."""
        metrics = [
            "# HELP mcp_tools_registered Number of registered tools",
            f"# TYPE mcp_tools_registered gauge",
            f"mcp_tools_registered {len(self.tools)}",
        ]
        await self._send_text(send, 200, "\n".join(metrics))

    async def _list_tools(self, send) -> None:
        """List all available tools."""
        tools = await self.list_tools()
        await self._send_json(send, 200, {"tools": tools})

    async def _call_tool(self, scope, receive, send) -> None:
        """Call a tool endpoint."""
        try:
            body = await self._get_request_body(scope, receive)
            message = json.loads(body)
            response = await self.handle_message(message)
            await self._send_json(send, 200, response)
        except json.JSONDecodeError as e:
            await self._send_json(send, 400, {"error": "Invalid JSON"})
        except Exception as e:
            log.error("Error in tool call", error=str(e), exc_info=True)
            await self._send_json(send, 500, {"error": str(e)})

    async def _cors_preflight(self, send) -> None:
        """Handle CORS preflight requests."""
        await self._send_json(send, 204, {})

    async def _not_found(self, send) -> None:
        """Handle 404 responses."""
        await self._send_json(send, 404, {"error": "Not found"})

    async def _send_json(self, send, status: int, data: Dict[str, Any]) -> None:
        """Send a JSON response."""
        await send(
            {
                "type": "http.response.start",
                "status": status,
                "headers": [[b"content-type", b"application/json"]],
            }
        )
        await send(
            {
                "type": "http.response.body",
                "body": json.dumps(data).encode(),
            }
        )

    async def _send_text(self, send, status: int, text: str) -> None:
        """Send a text response."""
        await send(
            {
                "type": "http.response.start",
                "status": status,
                "headers": [[b"content-type", b"text/plain"]],
            }
        )
        await send(
            {
                "type": "http.response.body",
                "body": text.encode(),
            }
        )

    async def _get_request_body(self, scope, receive) -> bytes:
        """Get the request body."""
        body = b""
        async for chunk in receive:
            body += chunk
        return body

    async def _run_websocket(self) -> None:
        """Run the server with WebSocket transport."""
        import websockets

        async def handle_client(websocket):
            log.info("Client connected")
            try:
                async for message in websocket:
                    data = json.loads(message)
                    response = await self.handle_message(data)
                    await websocket.send(json.dumps(response))
            except websockets.ConnectionClosed:
                log.info("Client disconnected")
            except Exception as e:
                log.error("WebSocket error", error=str(e), exc_info=True)

        server = await websockets.serve(handle_client, self.host, self.port)
        log.info("WebSocket server started", host=self.host, port=self.port)
        await server.wait_closed()
