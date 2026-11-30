# Contributing

Thanks for helping improve MCP Inspector Tutorials. This is a tutorial project — keep
changes small, readable, and instructive.

## Development setup

```bash
cp .env.example .env
docker compose up -d --build
```

Code, documents and tutorials are mounted into the `mcp-server` container, so
iteration is fast:

- **New/changed module in `mcp_template/`** → `docker compose restart mcp-server`
- **New file in `documents/` or `tutorials/`** → nothing, it's read live

## Adding tools, prompts, resources

A module is auto-discovered if it defines `register(server)` (resources take
`register(server, documents_dir, tutorials_dir)`). Drop the file into the
matching directory (`tools/`, `prompts/`, `resources/`) — see `README.md` for
a minimal example.

Conventions worth following:

- **Type hints on every parameter.** The Inspector generates input schemas
  and form fields from signatures — `str` → text field, `bool` → checkbox,
  `Literal[...]` → dropdown. Untyped params degrade the demo.
- **Docstrings matter.** They become the tool/prompt descriptions shown in
  the Inspector UI.
- **Never return secrets.** See `check_example_api_key` for the pattern:
  report that a value exists, never the value itself.
- **Update the lessons.** If your change alters what the Inspector shows,
  update the matching file in `tutorials/` — the UI names in lessons are
  written for Inspector **v2** (`Protocol` view, `Execute Tool`, `URIs`/
  `Templates` groups — not the v1 names `History`, `Run`, `Resource Templates`).

## Configuration changes

- New environment variables go in `.env.example` with a comment, and in the
  README config table. `.env` itself is gitignored — never commit it.
- If you change `MCP_PORT`, also update `inspector/mcp.json` (the Inspector's
  server catalog) — its URL is static JSON.

## Testing

```bash
python3 scripts/smoke_test.py                 # default http://localhost:8010/mcp
python3 scripts/smoke_test.py http://host:port/mcp
```

The smoke test uses tool-name subset checks, so additions won't break it —
but extend the `rpc()` calls to actually cover new functionality.

## Pull requests

- Keep PRs focused: one lesson, tool, or fix per PR is ideal.
- Describe what an Inspector user would *see* differently — this repo is
  about visible protocol behavior.
- If you add a lesson, link it from the tables in `README.md` and
  `tutorials/00-welcome.md`.

## Code of conduct

Be respectful and constructive. This repo follows the spirit of the
[Contributor Covenant](https://www.contributor-covenant.org/).
