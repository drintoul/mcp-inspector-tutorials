# Lesson 06 — Notifications, logs & the Protocol view

**Goal:** understand the traffic beyond request/response.

## The Protocol view — your best debugging tool

The **Protocol** tab in the monitoring sidebar logs every JSON-RPC message
in both directions (called **Messages** or **History** in older Inspector
versions):

- Requests you sent (`initialize`, `tools/list`, `tools/call`, …)
- Responses with full payloads
- Notifications (no `id` field — they're fire-and-forget)

When something misbehaves in your own server, reproduce it here and read the
raw exchange — you'll usually spot the problem without adding logging.

## Server log messages

Tools can emit log entries via `ctx.info()` / `ctx.warning()` etc. — you saw
them from `slow_task` in lesson 03. They arrive as
`notifications/message` and land in the Protocol view — this server doesn't
declare the `logging` capability, so there's no dedicated Logs tab.

> Note: the MCP logging capability is being superseded by the `stderr`
> approach — treat `ctx.info()` as "send a message to the client", not as
> your real logging. Real logs go to stdout → `docker compose logs`.

## Progress notifications

`ctx.report_progress()` produces `notifications/progress` — these only flow
when the *client* opts in by attaching a `progressToken` to the request's
`_meta`. The Inspector does this automatically; your own clients must do it
explicitly.

## List-changed notifications

Servers can emit `notifications/tools/list_changed` (and the prompts /
resources equivalents) when their surface changes — this server declares
`listChanged: false` since the set is fixed at startup. Watch for it if you
build a dynamic server.

## Ping

`ping` is the protocol-level heartbeat — every server must answer it.
Inspector v2 has no Ping button (v1 did); instead, watch the
`● Connected (Nms)` pill in the header, or open **Connection Info** on the
server card. If a `ping` ever appears in the Protocol view you can *replay*
it from there, but nothing sends one automatically.

## Try it

- Run `slow_task` again with the Protocol view open and watch
  `notifications/progress` stream by.
- In the Protocol view, find the very first `initialize` — expand it and
  read the `capabilities` your server advertised.

→ Continue to `tutorial://07-build-your-own`
