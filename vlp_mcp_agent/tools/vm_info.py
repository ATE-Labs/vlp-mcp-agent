"""VM info — wraps vlp-tools-agent /api/info with vmtoolsd fallback."""

import subprocess

from vlp_mcp_agent import agent_client


def get_vm_info() -> dict:
    """Return identity and configuration info for this VM.

    Tries the vlp-tools-agent REST endpoint (/api/info) first. Falls back to
    reading the OVF environment directly via vmtoolsd if the endpoint is not
    yet available or the agent is not running.

    Returns a dict with VM identity fields: requestId, vmName, account, tenant,
    cloudVappId, networks, websocketHubUrl, and bindingId where available.
    """
    result = agent_client.get_vm_info()
    if result is not None:
        return result

    return _read_vmtoolsd()


def _read_vmtoolsd() -> dict:
    """Read OVF guest info directly from VMware Tools."""
    try:
        result = subprocess.run(
            ["vmtoolsd", "--cmd", "info-get guestinfo.ovfenv"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            return {
                "source": "vmtoolsd",
                "raw_ovfenv": result.stdout.strip(),
                "note": "vlp-tools-agent /api/info not available; raw OVF env returned",
            }
        return {
            "source": "vmtoolsd",
            "error": result.stderr.strip() or "vmtoolsd returned non-zero exit code",
            "note": "Neither vlp-tools-agent nor vmtoolsd returned usable data",
        }
    except FileNotFoundError:
        return {
            "source": "none",
            "error": "vmtoolsd not found — is this a VMware VM?",
            "note": "vlp-tools-agent /api/info not available and vmtoolsd is not installed",
        }
    except Exception as e:
        return {"source": "none", "error": str(e)}
