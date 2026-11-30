"""Prompt modules.

Drop a new ``*.py`` file in this package and give it a
``register(server: MCPServer) -> None`` function that decorates handlers
with ``@server.prompt()``. It is picked up automatically at startup.
"""

import importlib
import pkgutil

from mcp.server.mcpserver import MCPServer


def register(server: MCPServer) -> None:
    for module_info in pkgutil.iter_modules(__path__):
        module = importlib.import_module(f".{module_info.name}", __package__)
        register_fn = getattr(module, "register", None)
        if callable(register_fn):
            register_fn(server)
