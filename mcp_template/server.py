import logging

from mcp.server.mcpserver import MCPServer
from starlette.requests import Request
from starlette.responses import JSONResponse

from mcp_template import __version__, prompts, resources, tools
from mcp_template.settings import Settings

logger = logging.getLogger(__name__)


def build_server(settings: Settings) -> MCPServer:
    server = MCPServer(
        name=settings.server_name,
        version=__version__,
        instructions=(
            "MCP Inspector tutorial server. Read the lessons via the "
            "tutorial://<name> resources, starting with tutorial://00-welcome."
        ),
    )

    tools.register(server)
    prompts.register(server)
    resources.register(server, settings.documents_dir, settings.tutorials_dir)

    @server.custom_route("/health", methods=["GET"])
    async def health(request: Request) -> JSONResponse:
        return JSONResponse(
            {
                "status": "ok",
                "server": settings.server_name,
                "version": __version__,
            }
        )

    return server


def main() -> None:
    settings = Settings.from_env()
    logging.basicConfig(
        level=settings.log_level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    server = build_server(settings)

    if settings.transport == "stdio":
        server.run(transport="stdio")
    elif settings.transport == "sse":
        server.run(transport="sse", host=settings.host, port=settings.port)
    else:
        logger.info(
            "Starting %s on http://%s:%s%s",
            settings.server_name,
            settings.host,
            settings.port,
            settings.streamable_http_path,
        )
        server.run(
            transport="streamable-http",
            host=settings.host,
            port=settings.port,
            streamable_http_path=settings.streamable_http_path,
        )


if __name__ == "__main__":
    main()
