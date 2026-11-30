# Lesson 08 — Add an LLM: chat with Ollama

**Goal:** close the loop the Inspector leaves open — put a real model
between the prompts and the tools.

The Inspector is deliberately deterministic: `prompts/get` renders messages
and stops, because there's no LLM attached. A real host (Claude Desktop, an
IDE) would send those messages to a model and run its tool calls.
`scripts/ollama_chat.py` is that host, in ~200 lines of stdlib Python:

```
messages -> ollama /api/chat -> tool_calls -> MCP tools/call -> repeat
```

## Prerequisites

- [Ollama](https://ollama.com) running on the host (`ollama serve`)
- A tools-capable model, e.g. `ollama pull llama3.1:8b`

## Steps

1. The default run reproduces lesson 04 end-to-end:

   ```bash
   python3 scripts/ollama_chat.py
   ```

   It reads `docs://flanders.md` via `resources/read`, gets
   `summarize_document` via `prompts/get`, sends the rendered messages to
   `llama3.1:8b`, and prints the answer.

2. Exercise the tools instead:

   ```bash
   python3 scripts/ollama_chat.py --message "roll a d20 for me"
   ```

   Watch the trace: `[ollama->mcp] tools/call roll_dice` is the model
   choosing a tool; `[mcp->ollama]` is the result going back.

3. Any prompt works; `@uri` args are fetched via `resources/read`:

   ```bash
   python3 scripts/ollama_chat.py --prompt brainstorm --arg topic=snacks
   python3 scripts/ollama_chat.py --prompt code_review --arg code=@docs://flanders.md
   ```

## What to notice

- **Tool schemas translate directly.** Each MCP `inputSchema` becomes an
  Ollama function `parameters` block — `to_ollama_tools()` is six lines.
- **Prompt arguments are always strings** — that's why `@docs://...` has to
  be resolved client-side; the server never sees the file.
- **The tool loop is client-side.** The server just answers `tools/call`;
  the *client* decides when to stop. `MAX_TOOL_ROUNDS` caps runaway loops.
- **Small models are imperfect hosts.** `llama3.1:8b` may call a tool it
  doesn't need (you'll see it echo its own summary). Try
  `--model qwen2.5:32b-instruct-q4_K_M` for comparison — the protocol
  doesn't change, only the model's choices do.
- Keep the Inspector's **Protocol** view in mind: the script sends the
  exact same `initialize` / `prompts/get` / `tools/call` JSON-RPC the UI
  does — print them and you're looking at what the Inspector logs.

## Try it

- Point it at your own tool from lesson 07:
  `--message "shout hello world"` should trigger a `tools/call shout`.
- Env overrides without flags: `MCP_URL`, `OLLAMA_HOST`, `OLLAMA_MODEL`.
