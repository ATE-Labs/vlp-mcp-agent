"""Script execution — via vlp-tools-agent REST API with direct subprocess fallback."""

import subprocess
import tempfile
from pathlib import Path
from typing import Optional

from vlp_mcp_agent import agent_client, config


def execute_script(
    name: str,
    script_type: str,
    inline: Optional[str] = None,
    url: Optional[str] = None,
    params: str = "",
    timeout: int = 120,
) -> dict:
    """Execute a script on this VM.

    Tries the vlp-tools-agent REST endpoint first (POST /api/script/execute) for
    consistent prod-mode guards and cross-platform support. Falls back to running
    the script directly via subprocess if the endpoint is not yet available.

    Args:
        name:        Script name (used as the filename, spaces replaced with _).
        script_type: One of 'sh', 'powershell', or 'python'.
        inline:      Script content as a string (mutually exclusive with url).
        url:         URL to download the script from (mutually exclusive with inline).
        params:      Optional string of parameters passed to the script.
        timeout:     Max seconds to wait for execution.

    Returns:
        dict with 'success' (bool), 'exitCode' (int), and 'message' (str).
    """
    if not inline and not url:
        return {"success": False, "exitCode": -1, "message": "Either 'inline' or 'url' must be provided."}
    if inline and url:
        return {"success": False, "exitCode": -1, "message": "Provide either 'inline' or 'url', not both."}

    payload = {
        "name": name.replace(" ", "_"),
        "type": script_type,
        "inline": inline or "",
        "url": url or "",
        "params": params,
    }

    result = agent_client.execute_script(payload, timeout=timeout)

    if result is not None:
        return result

    # vlp-tools-agent endpoint not available — fall back to direct execution
    return _execute_directly(name, script_type, inline, url, params, timeout)


def _execute_directly(
    name: str,
    script_type: str,
    inline: Optional[str],
    url: Optional[str],
    params: str,
    timeout: int,
) -> dict:
    """Run the script directly via subprocess when the agent endpoint is unavailable."""
    extensions = {"powershell": ".ps1", "python": ".py"}
    ext = extensions.get(script_type, ".sh")
    script_name = name.replace(" ", "_") + ext

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            script_path = Path(tmpdir) / script_name

            if inline:
                script_path.write_text(inline)
            elif url:
                import httpx
                r = httpx.get(url, timeout=timeout, follow_redirects=True)
                r.raise_for_status()
                script_path.write_bytes(r.content)

            if script_type == "python":
                cmd = f"python3 {script_path} {params}"
            elif script_type == "powershell":
                cmd = f"powershell.exe -File {script_path} {params}"
            else:
                script_path.chmod(0o755)
                cmd = f"{script_path} {params}"

            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=tmpdir,
            )
            message = result.stdout or result.stderr or ""
            return {
                "success": result.returncode == 0,
                "exitCode": result.returncode,
                "message": message.strip(),
                "note": "Executed directly (vlp-tools-agent /api/script/execute not yet available)",
            }
    except subprocess.TimeoutExpired:
        return {"success": False, "exitCode": -1, "message": f"Timed out after {timeout}s"}
    except Exception as e:
        return {"success": False, "exitCode": -1, "message": str(e)}
