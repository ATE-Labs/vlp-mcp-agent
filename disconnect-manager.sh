#!/usr/bin/env bash
# disconnect-manager.sh — stop vlp-mcp-agent on the manager VM.
#
# Usage:
#   ./disconnect-manager.sh <user>@<manager-host>

set -euo pipefail

if [[ $# -lt 1 ]]; then
    echo "Usage: $0 <user>@<manager-host>"
    exit 1
fi

REMOTE="$1"
SSH_PORT="${VLP_SSH_PORT:-5480}"

echo "Stopping vlp-mcp-agent on ${REMOTE} ..."
ssh -p "${SSH_PORT}" "${REMOTE}" "sudo systemctl stop vlp-mcp-agent"
echo "Done."
