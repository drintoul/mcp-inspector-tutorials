# Security Policy

## Reporting a vulnerability

Please **do not** open a public issue for security problems. Report them via
[GitHub Security Advisories](https://github.com/drintoul/mcp-inspector-tutorials/security/advisories/new)
on this repository. You should receive an acknowledgement within a few days.

## Supported versions

This is a tutorial project that tracks the latest released commit — only the
current `main` branch receives fixes.

## Security posture of this project

MCP Inspector Tutorials is a **local, single-user tutorial environment** — it is not
hardened for shared or network-facing deployment. Two deliberate trade-offs
you should understand before adapting it:

- **Inspector auth is disabled.** `docker-compose.yaml` sets
  `DANGEROUSLY_OMIT_AUTH=true`, which removes the Inspector's per-launch
  session token. This is only safe because both Inspector ports are published
  to `127.0.0.1` exclusively. If you widen either port binding (e.g.
  `0.0.0.0`), the Inspector backend — which can spawn processes — becomes
  reachable by anyone on the network. Never combine unauthenticated mode
  with a non-loopback binding.
- **Secrets live in `.env`.** The file is gitignored; `.env.example` carries
  only empty placeholders. Tools must never return secret values to clients
  (`check_example_api_key` demonstrates the safe pattern). If you
  accidentally commit a real secret, treat it as compromised and rotate it.

For anything production-facing, add authentication in front of the MCP
endpoint (`MCPServer` accepts auth providers) and keep the Inspector behind
its built-in token check or an authenticating reverse proxy.
