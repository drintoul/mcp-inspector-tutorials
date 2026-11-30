# Lesson 07 — Build your own

**Goal:** add a new tool, watch it appear in the Inspector.

## Add a tool

Create `mcp_template/tools/my_tool.py`:

```python
from mcp.server.mcpserver import MCPServer

def register(server: MCPServer) -> None:
    @server.tool()
    def shout(text: str) -> str:
        """SHOUT the text back."""
        return text.upper() + "!"
```

Then reload the server — `mcp_template/` is mounted into the container, so a
restart is enough (no rebuild):

```bash
docker compose restart mcp-server
```

Back in the Inspector: disconnect, reconnect, open **Tools** — `shout` is
there, with a schema generated from its signature. Call it.

> Auto-discovery: every module in `tools/` with a `register(server)` function
> is loaded at startup — the file name is up to you.

## Add a document

```bash
echo "# Notes" > documents/notes.md
```

Read `docs://notes.md` in the Resources tab — no restart at all, the
directory is served live.

## Add a prompt

Same pattern in `mcp_template/prompts/`, then `docker compose restart
mcp-server`.

## Re-run the smoke test

```bash
python3 scripts/smoke_test.py
```

The checks for tool *names* use `>=` (subset), so your additions won't break
it — extend it to cover your new tool for a real check.

## Where to go next

- The SDK: `mcp==2.3.0` — `MCPServer` API docs at
  `py.sdk.modelcontextprotocol.io`.
- Auth: `MCPServer(...)` accepts auth providers for real deployments.
- Other transports: set `MCP_TRANSPORT=stdio` and spawn the process directly
  from a client, or `sse` for the legacy transport.
- The remaining Inspector surface worth exploring: the **Apps** tab,
  **Export** (share server configs), and server-side **elicitation**
  (`ctx.elicit` — the server asks *you* questions mid-tool-call).

You've finished the tutorial tour — go build something. If you have a local
Ollama install, `tutorial://08-llm-ollama` is an optional extra lesson:
put a real model between the prompts and the tools.
