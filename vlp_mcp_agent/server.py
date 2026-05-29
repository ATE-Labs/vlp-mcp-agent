"""vlp-mcp-agent — MCP server for VLP lab VM automation.

Exposes VLP platform operations and general VM tooling as MCP tools accessible
to Cursor, Claude Code, and any other MCP-compatible AI agent via SSH tunnel.

Usage on the manager VM:
    python server.py                   # HTTP/SSE on localhost:8789
    python server.py --stdio           # stdio transport (SSH on-demand)
    python server.py --port 9000       # custom port
"""

import argparse

import httpx
from fastmcp import FastMCP

from vlp_mcp_agent import config
from vlp_mcp_agent.tools.shell import (
    download_file,
    list_directory,
    read_file,
    run_command,
    upload_file,
    write_file,
)
from vlp_mcp_agent.tools.script_exec import execute_script
from vlp_mcp_agent.tools.vlp_operations import trigger_vlp_operation
from vlp_mcp_agent.tools.vm_info import get_vm_info

# ---------------------------------------------------------------------------
# Server
# ---------------------------------------------------------------------------

mcp = FastMCP("vlp-mcp-agent")

# General VM tools
mcp.tool()(run_command)
mcp.tool()(read_file)
mcp.tool()(write_file)
mcp.tool()(list_directory)
mcp.tool()(upload_file)
mcp.tool()(download_file)

# VLP-specific tools
mcp.tool()(trigger_vlp_operation)
mcp.tool()(execute_script)
mcp.tool()(get_vm_info)

# HTTP pass-through — lets the AI make requests from the VM's network perspective
@mcp.tool()
def http_request(
    method: str,
    url: str,
    headers: dict = {},
    body: str = None,
    timeout: int = config.DEFAULT_TIMEOUT,
) -> dict:
    """Make an HTTP request FROM this VM's network — useful for reaching lab-internal
    endpoints that are not accessible from the developer's machine.

    Args:
        method:  HTTP method (GET, POST, PUT, DELETE, etc.).
        url:     Full URL to request.
        headers: Optional dict of HTTP headers.
        body:    Optional request body as a string.
        timeout: Max seconds to wait.

    Returns:
        dict with 'status' (int), 'headers' (dict), and 'body' (str).
    """
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        response = client.request(
            method=method.upper(),
            url=url,
            headers=headers,
            content=body.encode() if body else None,
        )
        return {
            "status": response.status_code,
            "headers": dict(response.headers),
            "body": response.text,
        }


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="vlp-mcp-agent: MCP server for VLP lab VM automation"
    )
    parser.add_argument(
        "--stdio",
        action="store_true",
        help="Use stdio transport (for SSH on-demand launch, no tunnel needed)",
    )
    parser.add_argument(
        "--host",
        default=config.HOST,
        help=f"Bind host for HTTP/SSE mode (default: {config.HOST})",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=config.PORT,
        help=f"Bind port for HTTP/SSE mode (default: {config.PORT})",
    )
    args = parser.parse_args()

    if args.stdio:
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="sse", host=args.host, port=args.port)


if __name__ == "__main__":
    main()
