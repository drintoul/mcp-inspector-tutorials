"""Basic tools used by tutorial lessons 02 (parameter types & results)."""

from typing import Literal

from mcp.server.mcpserver import MCPServer


def register(server: MCPServer) -> None:
    @server.tool()
    def echo(message: str) -> str:
        """Echo a message back to the caller."""
        return message

    @server.tool()
    def add(a: float, b: float) -> float:
        """Add two numbers together."""
        return a + b

    @server.tool()
    def greet(name: str, formal: bool = False) -> str:
        """Greet someone — demonstrates an optional boolean parameter."""
        if formal:
            return f"Good day, {name}."
        return f"Hey {name}!"

    @server.tool()
    def pick_color(shade: Literal["red", "green", "blue"]) -> str:
        """Pick a color — Literal types become a dropdown in the Inspector."""
        return f"You picked {shade}"
