"""Advanced tools used by tutorial lesson 03 (errors, progress, logs, context)."""

import asyncio
import os
import random

from mcp.server.mcpserver import Context, MCPServer


def register(server: MCPServer) -> None:
    @server.tool()
    def fail_demo(should_fail: bool = True) -> str:
        """Fail on purpose so you can see how tool errors render."""
        if should_fail:
            raise ValueError("This is a deliberate failure for tutorial purposes")
        return "You set should_fail=false, so I succeeded."

    @server.tool()
    async def slow_task(ctx: Context, steps: int = 5, delay_seconds: float = 1.0) -> str:
        """Report progress and send log messages while 'working'.

        `ctx` is injected by the SDK (not exposed as a parameter). The
        Inspector sends a progress token automatically, so calling this tool
        emits progress and log notifications into the client's stream.
        """
        await ctx.info(f"slow_task starting: {steps} steps at {delay_seconds}s each")
        for i in range(steps):
            await asyncio.sleep(delay_seconds)
            await ctx.report_progress(i + 1, steps, f"step {i + 1}/{steps}")
            await ctx.info(f"completed step {i + 1}/{steps}")
        await ctx.info("slow_task finished")
        return f"Finished {steps} steps in ~{steps * delay_seconds:g}s."

    @server.tool()
    def roll_dice(sides: int = 6, count: int = 1) -> list[int]:
        """Roll dice — returns structured output (a JSON array)."""
        return [random.randint(1, sides) for _ in range(count)]

    @server.tool()
    async def check_example_api_key() -> str:
        """Report whether EXAMPLE_API_KEY is configured (never returns the key)."""
        api_key = os.environ.get("EXAMPLE_API_KEY")
        if not api_key:
            return "EXAMPLE_API_KEY is not set. Add it to your .env file."
        return f"EXAMPLE_API_KEY is configured ({len(api_key)} characters)."
