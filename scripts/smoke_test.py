#!/usr/bin/env python3
"""End-to-end smoke test for the MCP server over streamable-http.

Usage:  python scripts/smoke_test.py [base_url]
Default base URL: http://localhost:8010/mcp (override to match MCP_PORT).
Only uses the standard library.
"""

import json
import sys
import urllib.error
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8010/mcp").rstrip("/")

passed = failed = 0
session_id = None


def check(name, ok, detail=""):
    global passed, failed
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))
    passed, failed = passed + ok, failed + (not ok)


def rpc(method, params=None, rid=None):
    body = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        body["params"] = params
    if rid is not None:
        body["id"] = rid
    req = urllib.request.Request(
        BASE,
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            **({"mcp-session-id": session_id} if session_id else {}),
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            sid = resp.headers.get("mcp-session-id")
            text = resp.read().decode()
    except urllib.error.HTTPError as e:
        text = e.read().decode()
        sid = None
    # Responses arrive as SSE "data: {...}" lines (or plain JSON).
    for line in text.splitlines():
        if line.startswith("data:"):
            return json.loads(line[5:].strip()), sid
    return (json.loads(text) if text.strip() else {}), sid


# --- handshake ---
result, session_id = rpc(
    "initialize",
    {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "smoke-test", "version": "0.1.0"},
    },
    rid=1,
)
info = result.get("result", {}).get("serverInfo", {})
check("initialize", bool(info) and bool(session_id), f"server={info}")

rpc("notifications/initialized")  # required before further requests

# --- tools ---
result, _ = rpc("tools/list", rid=2)
tools = {t["name"] for t in result.get("result", {}).get("tools", [])}
check(
    "tools/list",
    {"echo", "add", "greet", "pick_color", "fail_demo", "slow_task", "roll_dice", "check_example_api_key"} <= tools,
    f"tools={sorted(tools)}",
)

result, _ = rpc("tools/call", {"name": "add", "arguments": {"a": 2, "b": 40}}, rid=3)
check("tools/call add", result.get("result", {}).get("structuredContent", {}).get("result") == 42)

result, _ = rpc(
    "tools/call", {"name": "echo", "arguments": {"message": "hi"}}, rid=4
)
text = (result.get("result", {}).get("content") or [{}])[0].get("text", "")
check("tools/call echo", text == "hi")

result, _ = rpc("tools/call", {"name": "check_example_api_key"}, rid=5)
text = (result.get("result", {}).get("content") or [{}])[0].get("text", "")
check("tools/call check_example_api_key", "EXAMPLE_API_KEY" in text, text)

result, _ = rpc("tools/call", {"name": "nonexistent"}, rid=6)
check("tools/call unknown -> error", result.get("result", {}).get("isError") is True or "error" in result)

# --- prompts ---
result, _ = rpc("prompts/list", rid=7)
prompts = {p["name"] for p in result.get("result", {}).get("prompts", [])}
check(
    "prompts/list",
    {"greeting", "summarize_document", "code_review", "brainstorm"} <= prompts,
    f"prompts={sorted(prompts)}",
)

result, _ = rpc("prompts/get", {"name": "greeting", "arguments": {"name": "Ada"}}, rid=8)
msgs = result.get("result", {}).get("messages", [])
check(
    "prompts/get greeting",
    bool(msgs) and "Ada" in str(msgs[0].get("content", {})),
    msgs[0].get("content", {}).get("text", "")[:60] if msgs else "",
)

# --- resources ---
result, _ = rpc("resources/list", rid=9)
uris = {r["uri"] for r in result.get("result", {}).get("resources", [])}
check("resources/list", "server://info" in uris, f"uris={sorted(uris)}")

result, _ = rpc("resources/templates/list", rid=10)
templates = {t["uriTemplate"] for t in result.get("result", {}).get("resourceTemplates", [])}
check(
    "resources/templates/list",
    {"docs://{filename}", "tutorial://{name}"} <= templates,
    f"templates={sorted(templates)}",
)

result, _ = rpc("resources/read", {"uri": "docs://welcome.md"}, rid=11)
contents = result.get("result", {}).get("contents", [])
check(
    "resources/read docs://welcome.md",
    bool(contents) and "Welcome" in contents[0].get("text", ""),
)

result, _ = rpc("resources/read", {"uri": "docs://does-not-exist.md"}, rid=12)
check("resources/read missing -> error", "error" in result)

result, _ = rpc("resources/read", {"uri": "tutorial://00-welcome"}, rid=13)
contents = result.get("result", {}).get("contents", [])
check(
    "resources/read tutorial://00-welcome",
    bool(contents) and "Welcome" in contents[0].get("text", ""),
)

# --- health ---
with urllib.request.urlopen(BASE.rsplit("/mcp", 1)[0] + "/health") as resp:
    health = json.loads(resp.read())
check("GET /health", health.get("status") == "ok", str(health))

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
