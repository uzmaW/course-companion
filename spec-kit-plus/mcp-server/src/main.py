"""
Main entry point for the Course Companion MCP Server.
"""

import asyncio
import logging
import os
import sys
from pathlib import Path
from typing import Optional

import structlog
from dotenv import load_dotenv

from mcp_server.server import MCPServer

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.dev.ConsoleRenderer(),
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    logger_factory=structlog.stdlib.LoggerFactory(),
)

log = structlog.get_logger()


def setup_environment() -> None:
    """Load environment variables from .env file if present."""
    env_path = Path(__file__).parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
        log.info("Loaded environment variables", env_path=str(env_path))


def configure_logging() -> None:
    """Configure logging level based on environment."""
    log_level = os.getenv("LOG_LEVEL", "INFO")
    logging.getLogger().setLevel(log_level.upper())
    log.info("Logging configured", level=log_level)


async def run_server(
    host: str = "0.0.0.0",
    port: int = 8080,
    transport: str = "http",
    auth_disabled: bool = False,
) -> None:
    """Run the MCP server with the specified configuration."""
    server = MCPServer(
        host=host,
        port=port,
        transport=transport,
        auth_disabled=auth_disabled,
    )

    log.info(
        "Starting Course Companion MCP Server",
        host=host,
        port=port,
        transport=transport,
    )

    try:
        await server.run()
    except KeyboardInterrupt:
        log.info("Server shutdown requested")
    except Exception as e:
        log.error("Server error", error=str(e), exc_info=True)
        sys.exit(1)


def main() -> None:
    """Main entry point for the MCP server."""
    setup_environment()
    configure_logging()

    # Parse command line arguments
    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", "8080"))
    transport = os.getenv("MCP_TRANSPORT", "http")
    auth_disabled = os.getenv("MCP_AUTH_DISABLED", "").lower() == "true"

    # Allow command line overrides
    if len(sys.argv) > 1:
        if "--stdio" in sys.argv:
            transport = "stdio"
        elif "--websocket" in sys.argv:
            transport = "websocket"

    if len(sys.argv) > 2:
        port = int(sys.argv[2])

    # Run the server
    try:
        asyncio.run(run_server(host=host, port=port, transport=transport, auth_disabled=auth_disabled))
    except Exception as e:
        log.error("Fatal error", error=str(e), exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
