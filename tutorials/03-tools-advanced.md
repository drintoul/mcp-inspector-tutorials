# Lesson 03 — Tools: advanced

**Goal:** see errors, progress reporting, server logs, and structured output.

## The tools (defined in `mcp_template/tools/advanced.py`)

| Tool                    | What it demos                            |
| ----------------------- | ---------------------------------------- |
| `fail_demo`             | Exceptions → `isError` results           |
| `slow_task`             | Progress notifications + server log msgs |
| `roll_dice`             | Structured output (JSON array)           |
| `check_example_api_key` | Reading secrets from the environment     |

## Errors — `fail_demo`

| Field         | Type                            | Enter                                             |
| ------------- | ------------------------------- | ------------------------------------------------- |
| `should_fail` | boolean (optional, default on)  | Leave checked → deliberate `ValueError`; uncheck → success |

With `should_fail` on, the SDK catches the `ValueError` and returns a result
with `isError: true` and the message as text content — the Inspector shows
it in red. Execute it again unchecked for contrast.

> Errors are *results*, not connection failures — the protocol stays healthy.

## Progress & logging — `slow_task`

| Field           | Type                             | Enter                                  |
| --------------- | -------------------------------- | -------------------------------------- |
| `steps`         | integer (optional, default `5`)  | `5` — how many progress reports        |
| `delay_seconds` | number (optional, default `1.0`) | `1` — seconds to sleep between steps   |

There is no `ctx` field — the `Context` parameter is *injected* by the SDK
and never appears in the input schema. While it runs (~5s at defaults):

- A **Cancel** button replaces **Execute Tool** — v2 has no progress bar;
  instead the tool's `ctx.report_progress(step, total, "step i/5")` calls
  arrive as `notifications/progress` entries streaming into the **Protocol**
  view. The Inspector opts in by sending a `progressToken` with the request.
- **`ctx.info(...)`** calls produce `notifications/message` log entries —
  they stream into the Protocol view alongside the progress reports.

## Structured output — `roll_dice`

| Field   | Type                            | Enter                          |
| ------- | ------------------------------- | ------------------------------ |
| `sides` | integer (optional, default `6`) | `20` — faces per die           |
| `count` | integer (optional, default `1`) | `5` — how many dice to roll    |

The function returns a Python `list[int]`; the response contains both
`content` (text) and `structuredContent` (real JSON). Check the raw
response in the Protocol view.

## Environment secrets — `check_example_api_key`

No input fields — just hit **Execute Tool**. It reads `EXAMPLE_API_KEY` from `.env`
via the container's environment — and deliberately reports only that it
*exists*, never the value. Set a value in `.env`, `docker compose up -d`,
and rerun.

## Try it

- Call `slow_task` with `steps=10, delay_seconds=0.2` — faster progress.
- Open the **Protocol** view during `slow_task` to see progress notifications stream in.

→ Continue to `tutorial://04-prompts`
