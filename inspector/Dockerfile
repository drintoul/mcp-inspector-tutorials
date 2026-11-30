FROM ghcr.io/modelcontextprotocol/inspector:2.16.0

# The Inspector persists catalog mutations (server toggles, UI prefs) by
# writing mcp.json.tmp-* next to the catalog and renaming — the directory
# must be writable by the node user. A bind-mounted file can't provide
# that, so the catalog is baked into the image instead.
USER root
RUN mkdir -p /catalog && chown node:node /catalog
USER node
COPY mcp.json /catalog/mcp.json
