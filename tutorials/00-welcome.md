# Lesson 00 — Welcome

This server is a hands-on tutorial for the **MCP Inspector**, the official
debugging/exploration UI for MCP servers. Each lesson is served by this very
server as a `tutorial://` resource — so you'll learn the Inspector *by using
it*.

## What you have running

| Piece            | Where                                                    |
| ---------------- | -------------------------------------------------------- |
| MCP server       | `http://localhost:8010/mcp` (streamable-http transport)  |
| Inspector UI     | `http://localhost:6274`                                  |
| Server internals | `mcp_template/` in this repo — read it as you go         |

## How the lessons work

Each lesson tells you what to click in the Inspector and what to look for.
You can read the lessons right inside the Inspector (lesson 05 shows how:
open the **Resources** tab → resource templates → `tutorial://{name}`), or
just open the files in `tutorials/`.

## Lessons

| Resource                          | Topic                                   |
| --------------------------------- | --------------------------------------- |
| `tutorial://01-connecting`        | Connect & tour the dashboard            |
| `tutorial://02-tools-basics`      | List, inspect & call tools              |
| `tutorial://03-tools-advanced`    | Errors, progress, logs, structured out  |
| `tutorial://04-prompts`           | Prompt arguments & rendered messages    |
| `tutorial://05-resources`         | Static resources & URI templates        |
| `tutorial://06-notifications`     | Protocol view, logs, notifications       |
| `tutorial://07-build-your-own`    | Add your own tool and see it appear     |
| `tutorial://08-llm-ollama`        | Chat with a real LLM via Ollama         |

## The one thing to remember

Everything the Inspector shows you is a plain JSON-RPC exchange over the MCP
protocol. The **Protocol** view always shows the raw requests — when in doubt,
look there.

→ Continue to `tutorial://01-connecting`
