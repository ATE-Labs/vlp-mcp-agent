"""VLP platform operations — wraps the vlp-tools-agent REST API at localhost:8787."""

from vlp_mcp_agent import agent_client


def trigger_vlp_operation(operation: str, params: dict = {}) -> dict:
    """Trigger a VLP platform operation through the co-located vlp-tools-agent.

    The agent forwards the operation to the VLP WebSocket Hub (EGW), which acts on
    the lab vApp. Supported operations depend on the vlp-tools-agent version; 'killApp'
    is always available.

    Args:
        operation: The operation name (e.g. 'killApp').
        params:    Optional parameters for the operation (passed as JSON body).

    Returns:
        dict with 'success' (bool), 'status' (HTTP code), and 'body' (response text).
    """
    return agent_client.trigger_operation(operation, params)
