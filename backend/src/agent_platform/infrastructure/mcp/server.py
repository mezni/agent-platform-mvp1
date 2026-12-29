from mcp.server import MCPServer


def create_mcp_server() -> MCPServer:
    server = MCPServer(
        "agent-platform",
        instructions=(
            "Enterprise Agent Platform MCP server. "
            "Use the available tools to discover agents "
            "and interact with authorized executions."
        ),
    )

    return server
