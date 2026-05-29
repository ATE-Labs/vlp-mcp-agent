"""General-purpose shell and file tools (same capability set as ssh-agent-micro-mcp)."""

import base64
import subprocess
from pathlib import Path
from typing import Optional

from vlp_mcp_agent import config


def _checked_path(raw: str) -> Path:
    p = Path(raw).expanduser().resolve()
    for blocked in config.BLOCKED_PATHS:
        if str(p).startswith(blocked):
            raise ValueError(f"Path is blocked: {raw}")
    return p


def run_command(
    cmd: str,
    timeout: int = config.DEFAULT_TIMEOUT,
    cwd: Optional[str] = None,
) -> dict:
    """Run a shell command on this VM. Returns stdout, stderr, and exit_code."""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=cwd,
        )
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "exit_code": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {"stdout": "", "stderr": f"Timed out after {timeout}s", "exit_code": -1}


def read_file(path: str) -> str:
    """Read a text file on this VM and return its contents."""
    p = _checked_path(path)
    if p.stat().st_size > config.MAX_FILE_BYTES:
        raise ValueError(f"File exceeds {config.MAX_FILE_BYTES // (1024 * 1024)}MB limit")
    return p.read_text()


def write_file(path: str, content: str) -> str:
    """Write text content to a file on this VM, creating parent directories as needed."""
    p = _checked_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content)
    return f"Wrote {len(content)} chars to {p}"


def list_directory(path: str) -> list:
    """List a directory on this VM. Returns name, type (file/dir), and size."""
    p = _checked_path(path)
    entries = []
    for entry in sorted(p.iterdir(), key=lambda e: (not e.is_dir(), e.name.lower())):
        entries.append({
            "name": entry.name,
            "type": "dir" if entry.is_dir() else "file",
            "size": entry.stat().st_size,
        })
    return entries


def upload_file(path: str, content_b64: str) -> str:
    """Write a binary file from base64-encoded content. Use this to push files to the VM."""
    p = _checked_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    data = base64.b64decode(content_b64)
    p.write_bytes(data)
    return f"Wrote {len(data)} bytes to {p}"


def download_file(path: str) -> str:
    """Read a binary file from this VM and return its contents as base64."""
    p = _checked_path(path)
    if p.stat().st_size > config.MAX_FILE_BYTES:
        raise ValueError(f"File exceeds {config.MAX_FILE_BYTES // (1024 * 1024)}MB limit")
    return base64.b64encode(p.read_bytes()).decode()
