# Lesson 01 — Connecting

**Goal:** connect the Inspector to this server.

## Steps

1. Open the Inspector at `http://localhost:6274` — no auth token needed;
   `DANGEROUSLY_OMIT_AUTH` is set in `docker-compose.yaml` (safe only because
   the UI is bound to localhost).
2. The `mcp-inspector-tutorials` card is already in the server list — it's
   pre-registered in `inspector/mcp.json`, the catalog mounted into the
   Inspector container.
3. Flip the toggle on the card to **connect**.

> The card's URL is `http://mcp-server:8010/mcp` — `mcp-server`, not
> `localhost` — because the connection is made by the Inspector's backend
> *inside its container*. `localhost` there would mean the inspector
> container itself. Both containers share the compose network, where
> services resolve by name.

To add another server later, use **Add Servers** in the UI — entries are
written back to `inspector/mcp.json`.

## What you're looking at

After connecting, the dashboard shows:

- **Server info** — name/version (`mcp-inspector-tutorials`, from `MCPServer(name=...)`)
  and the negotiated protocol version.
- **Capabilities** — `tools`, `prompts`, `resources` — what this server
  declared during `initialize`.
- **Tabs** — Tools, Prompts, Resources, plus the Protocol/Network views in
  the monitoring sidebar.
- **Status** — the `● Connected (Nms)` pill in the header (Nms is how long
  the connect took) and the **Connection Info** button on the server card,
  which shows the initialize result, capabilities, and transport diagnostics.

## What's happening under the hood

Connecting sent a JSON-RPC `initialize` request; the server replied with its
`capabilities` + `serverInfo`. Then the Inspector sent
`notifications/initialized`. Open the **Protocol** view and you'll see both messages.

## Try it

- Disconnect and reconnect with the toggle; watch the Protocol view fill up.
- Note: there's no Ping button in Inspector v2 — the MCP `ping` method still
  exists on the wire (every server answers it), and the Connected pill plus
  Connection Info dialog are the UI's liveness checks.

→ Continue to `tutorial://02-tools-basics`
