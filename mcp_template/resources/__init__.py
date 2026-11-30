"""Resource modules.

Drop a new ``*.py`` file in this package and give it a
``register(server, documents_dir, tutorials_dir) -> None`` function that
decorates handlers with ``@server.resource("<uri>")``. It is picked up
automatically at startup.

- Files in ``documents/`` are served as ``docs://<filename>``
- Files in ``tutorials/`` are served as ``tutorial://<name>``
"""

import importlib
import pkgutil
from pathlib import Path

from mcp.server.mcpserver import MCPServer


def register(server: MCPServer, documents_dir: Path, tutorials_dir: Path) -> None:
    for module_info in pkgutil.iter_modules(__path__):
        module = importlib.import_module(f".{module_info.name}", __package__)
        register_fn = getattr(module, "register", None)
        if callable(register_fn):
            register_fn(server, documents_dir, tutorials_dir)
