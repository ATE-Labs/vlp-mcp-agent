"""HTTP client for the co-located vlp-tools-agent REST API (localhost:8787)."""

import httpx

from vlp_mcp_agent import config


def _client(timeout: int = config.DEFAULT_TIMEOUT) -> httpx.Client:
    return httpx.Client(base_url=config.VLP_AGENT_URL, timeout=timeout)


def trigger_operation(operation: str, params: dict) -> dict:
    """POST /api/operation/{operation} on the existing vlp-tools-agent."""
    try:
        with _client() as c:
            r = c.post(f"/api/operation/{operation}", json=params)
            return {
                "status": r.status_code,
                "success": r.status_code == 200,
                "body": r.text,
            }
    except httpx.ConnectError:
        return {
            "status": 0,
            "success": False,
            "body": f"Cannot connect to vlp-tools-agent at {config.VLP_AGENT_URL} — is it running?",
        }


def execute_script(payload: dict, timeout: int = 120) -> dict:
    """POST /api/script/execute on the existing vlp-tools-agent.

    Returns None if the endpoint does not exist (404) so callers can fall back
    to direct subprocess execution.
    """
    try:
        with _client(timeout=timeout) as c:
            r = c.post("/api/script/execute", json=payload)
            if r.status_code == 404:
                return None  # endpoint not yet added — caller should fall back
            r.raise_for_status()
            return r.json()
    except httpx.ConnectError:
        return {
            "success": False,
            "exitCode": -1,
            "message": f"Cannot connect to vlp-tools-agent at {config.VLP_AGENT_URL} — is it running?",
        }


def get_vm_info() -> dict | None:
    """GET /api/info on the existing vlp-tools-agent.

    Returns None if the endpoint does not exist so callers can fall back to
    reading vmtoolsd directly.
    """
    try:
        with _client() as c:
            r = c.get("/api/info")
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.json()
    except httpx.ConnectError:
        return None
