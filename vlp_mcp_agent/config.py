"""VLP MCP Agent — configuration loader."""

from pathlib import Path
from typing import Any

import yaml

_CONFIG_PATHS = [
    Path(__file__).parent.parent / "config.yaml",
    Path("/etc/vlp-mcp-agent/config.yaml"),
]


def load() -> dict[str, Any]:
    for path in _CONFIG_PATHS:
        if path.exists():
            return yaml.safe_load(path.read_text()) or {}
    return {}


_cfg = load()

HOST: str = _cfg.get("host", "127.0.0.1")
PORT: int = _cfg.get("port", 8789)
VLP_AGENT_URL: str = _cfg.get("vlp_agent_url", "http://localhost:8787")
DEFAULT_TIMEOUT: int = _cfg.get("default_timeout", 60)
MAX_FILE_BYTES: int = _cfg.get("max_file_size_mb", 10) * 1024 * 1024
BLOCKED_PATHS: list[str] = _cfg.get("blocked_paths", [])
