#!/usr/bin/env bash
# connect-manager.sh — start vlp-mcp-agent on the manager VM and open an SSH tunnel.
#
# Usage:
#   ./connect-manager.sh <user>@<manager-host>
#
# The manager VM uses SSH port 5480 (EPC HOL SKU vPOD standard).
# After this runs, Cursor can reach the MCP server at http://localhost:8789/sse

set -euo pipefail

if [[ $# -lt 1 ]]; then
    echo "Usage: $0 <user>@<manager-host>"
    echo "Example: $0 holuser@192.168.100.10"
    exit 1
fi

REMOTE="$1"
SSH_PORT="${VLP_SSH_PORT:-5480}"
MCP_PORT="${VLP_MCP_PORT:-8789}"
INSTALL_DIR="/opt/vlp-mcp-agent"

echo "Starting vlp-mcp-agent on ${REMOTE} (SSH port ${SSH_PORT}) ..."
ssh -p "${SSH_PORT}" "${REMOTE}" "sudo systemctl start vlp-mcp-agent"

echo "Opening SSH tunnel: localhost:${MCP_PORT} → ${REMOTE}:${MCP_PORT} ..."
echo "Press Ctrl-C to close the tunnel and stop the agent."

# Trap Ctrl-C to cleanly stop the service on disconnect
cleanup() {
    echo ""
    echo "Closing tunnel ..."
    ssh -p "${SSH_PORT}" "${REMOTE}" "sudo systemctl stop vlp-mcp-agent" 2>/dev/null || true
    echo "Done."
}
trap cleanup INT TERM

ssh -p "${SSH_PORT}" \
    -L "${MCP_PORT}:localhost:${MCP_PORT}" \
    -N \
    "${REMOTE}"
