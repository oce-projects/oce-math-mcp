"""MCP server (mcp 2.x, MCPServer, decision D25): lists the drawers (D122) or the 10 tools."""

from __future__ import annotations

import json
from typing import Any

import anyio
from mcp.server.mcpserver import MCPServer
from mcp_types import CallToolResult, TextContent
from mcp_types import Tool as MCPTool

from . import __version__, auto, drawers, schemas
from .dispatch import run_tool
from .pool import Cancel, ComputePool

INSTRUCTIONS = (
    "Deterministic and verifiable mathematics tools. A tool returns JSON: read result, units and "
    "warnings; when ok is false, error says how to correct the call. That JSON is for you: write the "
    "answer to the user in plain language, never as a list of those fields. Write small numbers "
    "as decimals, 0.000018 and not 1.8e-05: some clients cut the exponent. Use show_steps for the "
    "steps and math_verify to check an answer before giving it. To design something (an engine, a "
    "footing, a circuit, a pump) start with the tool projects: project_list, then project_guide."
)


class OceMathServer(MCPServer):
    """MCPServer with listing and calling of the tools taken from the JSON-Schema contract."""

    def __init__(self, pool: ComputePool | None) -> None:
        text = auto.INSTRUCTIONS if drawers.toolset() == "auto" else INSTRUCTIONS
        super().__init__(name="oce-math-mcp", version=__version__, instructions=text)
        self._pool = pool

    async def list_tools(self) -> list[MCPTool]:  # type: ignore[override]
        return [
            MCPTool(name=t["name"], description=t["description"], input_schema=t["parameters"])
            for t in drawers.listed_tools()
        ]

    def _tool_input_schema(self, name: str) -> dict[str, Any] | None:
        for tool in auto.TOOLS:
            if tool["name"] == name:
                return tool["parameters"]
        found = drawers.drawer_schema(name)
        if found is not None:
            return found["parameters"]
        try:
            return schemas.get_tool(name)["parameters"]
        except Exception:
            return None

    async def call_tool(  # type: ignore[override]
        self, name: str, arguments: dict[str, Any], context: Any = None
    ) -> CallToolResult:
        pool = self._pool
        if pool is not None:
            cancel = Cancel()
            try:
                resp = await anyio.to_thread.run_sync(
                    pool.call, name, arguments, cancel, abandon_on_cancel=True
                )
            except anyio.get_cancelled_exc_class():
                cancel.cancel()  # the client does not wait any more: free the process
                raise
        else:
            resp = await anyio.to_thread.run_sync(run_tool, name, arguments)
        text = json.dumps(resp, ensure_ascii=False)
        return CallToolResult(
            content=[TextContent(type="text", text=text)],
            structured_content=resp,
            is_error=not resp["ok"],
        )


def build_server(pool: ComputePool | None) -> OceMathServer:
    return OceMathServer(pool)
