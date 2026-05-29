#!/usr/bin/env bash
# install.sh — install vlp-mcp-agent on the manager VM (Linux)
#
# Usage:
#   ./install.sh
#
# Installs to /opt/vlp-mcp-agent/. Service is installed but NOT started.
# Start it manually or via connect-manager.sh from your local machine.

set -euo pipefail

INSTALL_DIR="/opt/vlp-mcp-agent"
SERVICE_NAME="vlp-mcp-agent"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installing vlp-mcp-agent to ${INSTALL_DIR} ..."

# Copy project files
sudo mkdir -p "${INSTALL_DIR}"
sudo cp -r "${SCRIPT_DIR}/vlp_mcp_agent" "${INSTALL_DIR}/"
sudo cp "${SCRIPT_DIR}/requirements.txt" "${INSTALL_DIR}/"
sudo cp "${SCRIPT_DIR}/config.yaml" "${INSTALL_DIR}/"

# Create virtualenv and install deps
if ! command -v python3 &>/dev/null; then
    echo "ERROR: python3 not found. Install Python 3.11+ first."
    exit 1
fi

sudo python3 -m venv "${INSTALL_DIR}/venv"
sudo "${INSTALL_DIR}/venv/bin/pip" install --quiet --upgrade pip
sudo "${INSTALL_DIR}/venv/bin/pip" install --quiet -r "${INSTALL_DIR}/requirements.txt"

# Install systemd service
sudo cp "${SCRIPT_DIR}/vlp-mcp-agent.service" "/etc/systemd/system/${SERVICE_NAME}.service"
sudo systemctl daemon-reload

echo ""
echo "Installation complete."
echo "  Start:   sudo systemctl start ${SERVICE_NAME}"
echo "  Stop:    sudo systemctl stop ${SERVICE_NAME}"
echo "  Logs:    journalctl -u ${SERVICE_NAME} -f"
echo ""
echo "Or use connect-manager.sh from your local machine to start on demand."
