# Lesson 02 — Tools: basics

**Goal:** list tools, read their input schemas, and call them.

## The tools (defined in `mcp_template/tools/basics.py`)

| Tool         | What it demos                          |
| ------------ | -------------------------------------- |
| `echo`       | One string parameter                   |
| `add`        | Two number parameters, numeric result  |
| `greet`      | Optional boolean parameter             |
| `pick_color` | `Literal` type → enum dropdown         |

## Steps

1. Open the **Tools** tab. The list comes from a `tools/list` request —
   check it in the **Protocol** view.
2. Click a tool. The right panel shows its **input schema** — generated
   automatically from the function's signature and type hints; the docstring
   becomes the description. Required fields are marked; optional fields have
   defaults and can be left alone.
3. Fill in the fields per tool below and hit **Execute Tool**.

### `echo` — one required string

| Field     | Type              | Enter                                   |
| --------- | ----------------- | --------------------------------------- |
| `message` | string (required) | Any text, e.g. `hello mcp`              |

Expected result: your text back as `content: [{type: "text", text: ...}]`.

### `add` — two required numbers

| Field | Type              | Enter                          |
| ----- | ----------------- | ------------------------------ |
| `a`   | number (required) | `2`                            |
| `b`   | number (required) | `40`                           |

Expected result: `42`. Notice the response also includes
`structuredContent` — the SDK turns typed return values into JSON
automatically. Decimals like `2.5` work too (the hint is `float`).

### `greet` — required string + optional boolean

| Field    | Type                           | Enter                                     |
| -------- | ------------------------------ | ----------------------------------------- |
| `name`   | string (required)              | `Ada`                                     |
| `formal` | boolean (optional, default off)| Leave unchecked → `Hey Ada!`; check it → `Good day, Ada.` |

Run it both ways to see the default apply.

### `pick_color` — enum dropdown

| Field   | Type                        | Enter                            |
| ------- | --------------------------- | -------------------------------- |
| `shade` | dropdown (required)         | `red`, `green`, or `blue`        |

The `Literal[...]` annotation renders as a dropdown of allowed values —
there's nothing to type. Schema validation would reject any other value
before the function runs.

## What to notice

- Type hints drive the whole UX: strings → text fields, numbers → number
  fields, booleans → checkboxes, `Literal` → dropdowns.
- Every call appears in the **Protocol** view as a `tools/call` request — expand it to
  see the exact arguments and the raw JSON-RPC response.

## Try it

- Call `echo` with a very long string — nothing special, but good to see
  there's no hidden magic.
- Call `add` leaving a field empty — the Inspector validates required fields.

→ Continue to `tutorial://03-tools-advanced`
