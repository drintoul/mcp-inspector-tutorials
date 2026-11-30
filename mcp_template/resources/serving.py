"""Resources used by tutorial lesson 05 (static, templates, documents)."""

import json
from pathlib import Path

from mcp.server.mcpserver import MCPServer


def _read_under(base: Path, name: str) -> str:
    """Read a file below `base`, refusing anything outside it."""
    path = (base / name).resolve()
    if not path.is_relative_to(base) or not path.is_file():
        alt = (base / f"{name}.md").resolve()
        if alt.is_relative_to(base) and alt.is_file():
            path = alt
        else:
            raise ValueError(f"Not found: {name}")
    return path.read_text(encoding="utf-8")


def register(server: MCPServer, documents_dir: Path, tutorials_dir: Path) -> None:
    docs_base = documents_dir.resolve()
    tutorials_base = tutorials_dir.resolve()

    @server.resource(
        "docs://{filename}",
        name="documents",
        description="Files from documents/, e.g. docs://welcome.md",
        mime_type="text/markdown",
    )
    def read_document(filename: str) -> str:
        return _read_under(docs_base, filename)

    @server.resource(
        "tutorial://{name}",
        name="tutorials",
        description="Inspector tutorial lessons, e.g. tutorial://01-connecting",
        mime_type="text/markdown",
    )
    def read_tutorial(name: str) -> str:
        return _read_under(tutorials_base, name)

    @server.resource(
        "server://info",
        name="server-info",
        description="Basic information about this MCP server",
        mime_type="application/json",
    )
    def server_info() -> str:
        return json.dumps(
            {
                "documents": sorted(p.name for p in docs_base.glob("*") if p.is_file())
                if docs_base.is_dir()
                else [],
                "tutorials": sorted(
                    p.name for p in tutorials_base.glob("*") if p.is_file()
                )
                if tutorials_base.is_dir()
                else [],
            },
            indent=2,
        )
