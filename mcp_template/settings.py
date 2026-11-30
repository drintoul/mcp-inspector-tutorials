from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Picks up a local .env for development. Variables already present in the
# environment (e.g. injected by docker compose env_file) are not overridden.
load_dotenv()


@dataclass(frozen=True)
class Settings:
    server_name: str
    transport: str
    host: str
    port: int
    streamable_http_path: str
    log_level: str
    documents_dir: Path
    tutorials_dir: Path
    example_api_key: str | None

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            server_name=os.environ.get("MCP_SERVER_NAME", "mcp-inspector-tutorials"),
            transport=os.environ.get("MCP_TRANSPORT", "streamable-http"),
            host=os.environ.get("MCP_HOST", "0.0.0.0"),
            port=int(os.environ.get("MCP_PORT", "8000")),
            streamable_http_path=os.environ.get("MCP_STREAMABLE_HTTP_PATH", "/mcp"),
            log_level=os.environ.get("MCP_LOG_LEVEL", "INFO"),
            documents_dir=Path(os.environ.get("MCP_DOCUMENTS_DIR", "documents")),
            tutorials_dir=Path(os.environ.get("MCP_TUTORIALS_DIR", "tutorials")),
            example_api_key=os.environ.get("EXAMPLE_API_KEY") or None,
        )
