#!/usr/bin/env python3
"""Chat with a local Ollama model wired to this MCP server.

The Inspector renders prompts and calls tools, but it has no LLM attached —
this script is the missing piece. It fetches prompt messages and tool
schemas over the MCP protocol, then drives a tool-calling loop against an
Ollama model:

    messages -> ollama /api/chat -> tool_calls -> MCP tools/call -> repeat

Usage:
    python3 scripts/ollama_chat.py                      # summarize docs://flanders.md
    python3 scripts/ollama_chat.py --message "roll a d20 for me"
    python3 scripts/ollama_chat.py --prompt brainstorm --arg topic=snacks
    python3 scripts/ollama_chat.py --prompt summarize_document \
        --arg document=@docs://welcome.md --arg focus=history

Arg values starting with @ are resolved via resources/read, so a prompt can
be fed a real server resource. Env overrides: MCP_URL, OLLAMA_HOST,
OLLAMA_MODEL. Only uses the standard library.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

MAX_TOOL_ROUNDS = 8


def parse_args():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument(
        "--mcp-url",
        default=os.environ.get("MCP_URL", "http://localhost:8010/mcp"),
        help="streamable-http endpoint (env: MCP_URL)",
    )
    p.add_argument(
        "--ollama",
        default=os.environ.get("OLLAMA_HOST", "http://localhost:11434"),
        help="Ollama base URL (env: OLLAMA_HOST)",
    )
    p.add_argument(
        "--model",
        default=os.environ.get("OLLAMA_MODEL", "llama3.1:8b"),
        help="Ollama model — must support tools (env: OLLAMA_MODEL)",
    )
    p.add_argument("--prompt", help="MCP prompt name (default: summarize_document)")
    p.add_argument(
        "--arg",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="prompt argument; @uri values are fetched via resources/read",
    )
    p.add_argument("--message", help="send a raw user message instead of a prompt")
    return p.parse_args()


class McpClient:
    """Minimal streamable-http client — same wire protocol the Inspector speaks."""

    def __init__(self, base):
        self.base = base.rstrip("/")
        self.session_id = None
        self._rid = 0

    def rpc(self, method, params=None):
        body = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            body["params"] = params
        if method != "notifications/initialized":
            self._rid += 1
            body["id"] = self._rid
        req = urllib.request.Request(
            self.base,
            data=json.dumps(body).encode(),
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                **({"mcp-session-id": self.session_id} if self.session_id else {}),
            },
        )
        try:
            with urllib.request.urlopen(req) as resp:
                if resp.headers.get("mcp-session-id"):
                    self.session_id = resp.headers["mcp-session-id"]
                text = resp.read().decode()
        except urllib.error.HTTPError as e:
            text = e.read().decode()
        # Responses arrive as SSE "data: {...}" lines (or plain JSON).
        for line in text.splitlines():
            if line.startswith("data:"):
                return json.loads(line[5:].strip())
        return json.loads(text) if text.strip() else {}

    def connect(self):
        result = self.rpc(
            "initialize",
            {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "ollama-chat", "version": "0.1.0"},
            },
        )
        self.rpc("notifications/initialized")
        return result.get("result", {}).get("serverInfo", {})

    def call(self, method, params=None):
        result = self.rpc(method, params)
        if "error" in result:
            raise RuntimeError(f"{method} failed: {result['error']}")
        return result.get("result", {})

    def list_tools(self):
        return self.call("tools/list").get("tools", [])

    def call_tool(self, name, arguments):
        return self.call("tools/call", {"name": name, "arguments": arguments})

    def get_prompt(self, name, arguments):
        return self.call(
            "prompts/get", {"name": name, "arguments": arguments}
        ).get("messages", [])

    def read_resource(self, uri):
        contents = self.call("resources/read", {"uri": uri}).get("contents", [])
        return "\n".join(c.get("text", "") for c in contents)


def to_ollama_tools(mcp_tools):
    """Map MCP inputSchema onto Ollama's function-calling format."""
    return [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t.get("description", ""),
                "parameters": t.get("inputSchema", {"type": "object"}),
            },
        }
        for t in mcp_tools
    ]


def mcp_messages_to_chat(messages):
    """MCP prompt messages -> Ollama chat messages (text blocks only)."""
    chat = []
    for m in messages:
        content = m.get("content", {})
        text = content.get("text", "") if isinstance(content, dict) else str(content)
        chat.append({"role": m.get("role", "user"), "content": text})
    return chat


def tool_result_text(result):
    """Flatten a tools/call result into a string for the tool-role message."""
    parts = [c.get("text", "") for c in result.get("content", []) if c.get("type") == "text"]
    if result.get("structuredContent") is not None:
        parts.append(json.dumps(result["structuredContent"]))
    text = "\n".join(p for p in parts if p)
    return ("ERROR: " + text) if result.get("isError") else (text or "(no output)")


def ollama_chat(base, model, messages, tools):
    req = urllib.request.Request(
        f"{base.rstrip('/')}/api/chat",
        data=json.dumps(
            {"model": model, "messages": messages, "tools": tools, "stream": False}
        ).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read())["message"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ollama /api/chat failed: {e.read().decode()}")


def resolve_arg(client, value):
    """@docs://x -> the resource's text; anything else passes through."""
    if value.startswith("@"):
        uri = value[1:]
        print(f"[mcp] resources/read {uri}")
        return client.read_resource(uri)
    return value


def main():
    args = parse_args()
    client = McpClient(args.mcp_url)

    info = client.connect()
    print(f"[mcp] connected to {info.get('name', '?')} v{info.get('version', '?')}")

    tools = client.list_tools()
    print(f"[mcp] tools/list -> {len(tools)} tools: {', '.join(t['name'] for t in tools)}")

    if args.message:
        chat = [{"role": "user", "content": args.message}]
    else:
        name = args.prompt or "summarize_document"
        prompt_args = dict(a.split("=", 1) for a in args.arg)
        if name == "summarize_document" and not prompt_args:
            prompt_args = {"document": "@docs://flanders.md"}
        prompt_args = {k: resolve_arg(client, v) for k, v in prompt_args.items()}
        print(f"[mcp] prompts/get {name} {sorted(prompt_args)}")
        chat = mcp_messages_to_chat(client.get_prompt(name, prompt_args))

    # Without this, small models sometimes emit tool calls as raw JSON text
    # in `content` instead of using the structured `tool_calls` field.
    chat.insert(
        0,
        {
            "role": "system",
            "content": "You are a helpful assistant with access to tools. "
            "Use them when they help, and answer in plain prose.",
        },
    )

    ollama_tools = to_ollama_tools(tools)
    for _ in range(MAX_TOOL_ROUNDS):
        msg = ollama_chat(args.ollama, args.model, chat, ollama_tools)
        calls = msg.get("tool_calls") or []
        chat.append(msg)
        if not calls:
            print(f"\n[assistant] {msg.get('content', '').strip()}")
            return
        for call in calls:
            fn = call["function"]
            print(f"[ollama->mcp] tools/call {fn['name']} {json.dumps(fn['arguments'])}")
            result = client.call_tool(fn["name"], fn["arguments"])
            text = tool_result_text(result)
            print(f"[mcp->ollama] {text[:200]}")
            chat.append({"role": "tool", "name": fn["name"], "content": text})

    print(f"Stopped after {MAX_TOOL_ROUNDS} tool rounds.", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, urllib.error.URLError) as e:
        sys.exit(f"error: {e}")
