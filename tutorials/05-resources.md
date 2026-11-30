# Lesson 05 — Resources

**Goal:** read static resources and parameterized resource templates.

Resources are read-only data the server exposes — files, config, records.
Two flavors:

- **Static resources** — fixed URIs listed by `resources/list`.
- **Resource templates** — URIs with `{params}` listed by
  `resources/templates/list`; the client fills the parameter in.

## The resources (defined in `mcp_template/resources/serving.py`)

| URI                     | Kind     | Source                          |
| ----------------------- | -------- | ------------------------------- |
| `server://info`         | static   | JSON generated on the fly       |
| `docs://{filename}`     | template | files in `documents/`           |
| `tutorial://{name}`     | template | these lessons, in `tutorials/`  |

## Steps

1. Open the **Resources** tab. Static URIs are grouped under **URIs** —
   you'll see `server-info`. Click it to read `server://info`:
   `application/json` content listing the document and tutorial files the
   server can see.
2. Resource templates are grouped under **Templates**. Click `documents`
   — it shows the `docs://{filename}` template with a `filename` field.
   Enter `welcome.md` and hit **Read Resource**. You just read
   `documents/welcome.md` through the protocol.
3. Do the same for **`tutorials`** (`tutorial://{name}`) — try
   `02-tools-basics` (the `.md` extension is optional; the handler falls
   back to `{name}.md`). This is the self-referential trick: you're reading
   lessons *through* MCP.
4. Try `filename = nope.md` — a missing file raises `ValueError`, which the
   Inspector shows as an error response (unlike tools, resource errors are
   protocol errors, not `isError` results).

## What to notice

- `mime_type` set in `@server.resource(...)` controls how the Inspector
  renders the content (markdown renders, JSON pretty-prints).
- URI *schemes* (`docs://`, `server://`, `tutorial://`) are arbitrary —
  pick ones that describe your data.
- Template functions get the `{param}` as a typed function argument —
  same signature-to-URI matching as tools.

## Try it

- `echo 'hello from me' > documents/mine.md` on the host, then read
  `docs://mine.md` — no restart needed, `documents/` is a live mount.

→ Continue to `tutorial://06-notifications`
