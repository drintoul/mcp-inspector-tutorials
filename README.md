# MCP Inspector Tutorials

A hands-on tutorial environment for the **[MCP Inspector](https://github.com/modelcontextprotocol/inspector)** — the official UI for exploring and debugging
[Model Context Protocol](https://modelcontextprotocol.io) servers.

The repo runs two containers: a Python MCP server (official `mcp` SDK v2,
`MCPServer`) purpose-built with tools/prompts/resources that each demonstrate
an Inspector feature, and the Inspector UI itself. The lessons are served
*by the server* as `tutorial://` resources — you learn the Inspector by using it.

## Why this repo exists

I built this repo to teach myself how to use the **full functionality of the
MCP Inspector** — the best-in-class way to interact with and test an MCP
server. Rather than read docs in the abstract, I wanted a real server whose
every feature exists to exercise one corner of the Inspector: tools with
every parameter type, errors, progress notifications, logging, prompts with
arguments, static resources and URI templates, protocol-level notifications,
and the request/response inspector itself. Building it taught me both sides
of the protocol — what a server can expose and how the Inspector surfaces it —
and the result doubles as a tutorial for anyone else doing the same.

```mermaid
flowchart LR
    Browser["Browser<br/>localhost:6274"] -->|HTTP| Inspector["mcp-inspector-tutorials-inspector<br/>Inspector UI + backend"]
    Inspector -->|"Streamable HTTP<br/>http://mcp-server:8010/mcp"| Server["mcp-inspector-tutorials<br/>MCP server"]
    Server --> Docs["documents/<br/>docs:// resources"]
    Server --> Tutorials["tutorials/<br/>tutorial:// resources"]
    Server --> Code["mcp_template/<br/>tools · prompts · resources"]
```

## Quickstart

```bash
cp .env.example .env          # adjust ports/secrets as needed
docker compose up -d --build
```

| Container                           | What                                     |
| ----------------------------------- | ---------------------------------------- |
| `mcp-inspector-tutorials`           | MCP server → `http://localhost:8010/mcp` |
| `mcp-inspector-tutorials-inspector` | Inspector UI → `http://localhost:6274`   |

Then:

1. Open `http://localhost:6274` — no token needed, auth is disabled because
   the UI is bound to localhost only (see `DANGEROUSLY_OMIT_AUTH` in
   `docker-compose.yaml`).
2. Flip the toggle on the `mcp-inspector-tutorials` card to connect — it's
   pre-registered via `inspector/mcp.json` (which also replaces the
   Inspector's three built-in example servers).
3. Start with **lesson 00** — Resources tab → templates → `tutorial://{name}`
   → enter `00-welcome`. Or just read `tutorials/` here on disk.

![MCP Inspector server dashboard](screenshots/inspector.png)

## The lessons

| Resource                       | Topic                                          |
| ------------------------------ | ---------------------------------------------- |
| `tutorial://00-welcome`        | Overview & how the lessons work                |
| `tutorial://01-connecting`     | Connect the server, dashboard tour             |
| `tutorial://02-tools-basics`   | List/inspect/call tools, parameter types       |
| `tutorial://03-tools-advanced` | Errors, progress reports, logs, structured out |
| `tutorial://04-prompts`        | Prompt arguments & rendered message lists      |
| `tutorial://05-resources`      | Static resources & URI templates               |
| `tutorial://06-notifications`  | Protocol view, notifications, ping             |
| `tutorial://07-build-your-own` | Add your own tool and see it appear            |
| `tutorial://08-llm-ollama`     | Chat with a real LLM via Ollama (optional)     |

## The demo surface

Each module exists to make one Inspector feature visible:

| Module                              | Demos                                                   |
| ----------------------------------- | ------------------------------------------------------- |
| `tools/basics.py`                   | `echo`, `add`, `greet` (optional bool), `pick_color` (enum dropdown) |
| `tools/advanced.py`                 | `fail_demo` (errors), `slow_task` (progress + `ctx` logs), `roll_dice` (structured output), `check_example_api_key` |
| `prompts/lessons.py`                | `greeting`, `summarize_document`, `code_review`, `brainstorm` (multi-message) |
| `resources/serving.py`              | `docs://{filename}`, `tutorial://{name}`, `server://info` |

## Layout

```
.
├── docker-compose.yaml        # Server + Inspector (project: mcp-inspector-tutorials)
├── Dockerfile
├── requirements.txt           # mcp==2.3.0, python-dotenv
├── .env / .env.example        # Configuration + secrets
├── inspector/                 # Inspector image: bakes in mcp.json as a writable catalog
├── documents/                 # Served live as docs://<filename>
├── tutorials/                 # Served live as tutorial://<name>
├── scripts/smoke_test.py      # End-to-end test over the MCP protocol
├── scripts/ollama_chat.py     # LLM host: Ollama + MCP tool-calling loop
└── mcp_template/              # The server (mounted live — restart to reload)
    ├── server.py              # Builds MCPServer, adds /health, runs transport
    ├── settings.py            # Reads configuration from environment / .env
    ├── tools/                 # Auto-discovered tool modules
    ├── prompts/               # Auto-discovered prompt modules
    └── resources/             # Auto-discovered resource modules
```

## Iterating

Code, documents and tutorials are all mounted into the container:

- **New tool/prompt/resource module** → `docker compose restart mcp-server`
- **New document or tutorial file** → nothing at all, it's read live

A module is picked up if it defines a `register(server)` function
(resources take `register(server, documents_dir, tutorials_dir)`):

```python
# mcp_template/tools/my_tool.py
from mcp.server.mcpserver import MCPServer

def register(server: MCPServer) -> None:
    @server.tool()
    def shout(text: str) -> str:
        """SHOUT the text back."""
        return text.upper() + "!"
```

## Testing

```bash
python3 scripts/smoke_test.py                 # http://localhost:8010/mcp
python3 scripts/smoke_test.py http://host:port/mcp
```

Covers initialize, tools, prompts, resources, and `/health` — extend the
`rpc()` calls to test your own additions.

## Chatting with a local LLM

The Inspector is deliberately deterministic — `prompts/get` renders
messages and stops; there is no model attached. `scripts/ollama_chat.py`
closes that loop with a local [Ollama](https://ollama.com) model: it pulls
tool schemas and prompt messages over MCP, then runs a tool-calling chat
loop. Stdlib only — no new dependencies.

```bash
ollama pull llama3.1:8b                    # once; any tools-capable model works
python3 scripts/ollama_chat.py             # summarize docs://flanders.md
python3 scripts/ollama_chat.py --message "roll a d20 for me"
python3 scripts/ollama_chat.py --prompt brainstorm --arg topic=mcp
```

Prompt args starting with `@` are fetched via `resources/read`, so a real
document can feed a prompt. Details in `tutorial://08-llm-ollama`.

## Configuration

All configuration comes from environment variables — injected by compose via
`env_file`, or loaded from `.env` by `python-dotenv` for local runs
(`python -m mcp_template`, Python ≥ 3.10 + `pip install -r requirements.txt`).
`.env` is gitignored; document new variables in `.env.example`.

| Variable                   | Default           | Description                                 |
| -------------------------- | ----------------- | ------------------------------------------- |
| `MCP_SERVER_NAME`          | `mcp-inspector-tutorials`   | Server name reported to clients             |
| `MCP_TRANSPORT`            | `streamable-http` | `streamable-http`, `sse`, or `stdio`        |
| `MCP_HOST`                 | `0.0.0.0`         | Bind address (HTTP transports)              |
| `MCP_PORT`                 | `8010`            | Port; must match the URL in `inspector/mcp.json` |
| `MCP_STREAMABLE_HTTP_PATH` | `/mcp`            | URL path of the MCP endpoint                |
| `MCP_LOG_LEVEL`            | `INFO`            | Python logging level                        |
| `MCP_DOCUMENTS_DIR`        | `documents`       | Directory served as `docs://` resources     |
| `MCP_TUTORIALS_DIR`        | `tutorials`       | Directory served as `tutorial://` resources |
| `MCP_INSPECTOR_UI_PORT`    | `6274`            | Inspector web UI port (localhost only)      |
| `MCP_INSPECTOR_PROXY_PORT` | `6277`            | Inspector backend proxy port (localhost)    |
| `EXAMPLE_API_KEY`          | —                 | Example secret; pattern for your own keys   |

## Notes

- Targets `mcp` SDK v2 (`from mcp.server.mcpserver import MCPServer`). On the
  v1 SDK the equivalent was `mcp.server.fastmcp.FastMCP` — pin `mcp<2` for it.
- Inspector ports are published to `127.0.0.1` only — its backend can spawn
  processes, don't expose it on the LAN. `DANGEROUSLY_OMIT_AUTH` relies on
  this binding for safety.
- The Inspector persists UI state (server toggles, pagination prefs) into
  its catalog via atomic temp-file writes — that's why `mcp.json` is baked
  into a small derived image (`inspector/Dockerfile`) with a `node`-writable
  `/catalog` instead of bind-mounted. To change the server list: edit
  `inspector/mcp.json`, then `docker compose up -d --build inspector`.
- Never return secret values from tools; `check_example_api_key` shows the
  safe pattern.

## Contributing, security & license

- [CONTRIBUTING.md](CONTRIBUTING.md) — dev setup, conventions, testing
- [SECURITY.md](SECURITY.md) — reporting vulnerabilities + this project's
  security posture (read before exposing the Inspector beyond localhost)
- [LICENSE](LICENSE) — MIT
