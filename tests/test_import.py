from __future__ import annotations


def test_import_exports_client_and_errors() -> None:
    from edgarparser import EdgarAPIError, EdgarClient, EdgarError

    assert EdgarClient.__name__ == "EdgarClient"
    assert EdgarError.__name__ == "EdgarError"
    assert issubclass(EdgarAPIError, EdgarError)
    assert hasattr(EdgarClient, "get_financials")
    assert hasattr(EdgarClient, "warm_metric_cache_status")


def test_import_and_injected_construction_have_no_server_or_network_startup() -> None:
    import os
    from pathlib import Path
    import subprocess
    import sys

    source_root = Path(__file__).resolve().parents[1] / "src"
    script = """
import builtins
import os
import requests
import sys

def forbidden(*args, **kwargs):
    raise AssertionError("SDK import/construction attempted HTTP or secret access")

original_import = builtins.__import__
def producer_only(name, *args, **kwargs):
    if name.split(".")[0] in {"fastmcp", "mcp_server", "edgar_api", "edgar_parser",
                              "agent_gateway"}:
        raise AssertionError("SDK imported server/gateway: " + name)
    return original_import(name, *args, **kwargs)

builtins.__import__ = producer_only
requests.Session = forbidden
requests.sessions.Session.request = forbidden
os.getenv = forbidden
from edgarparser import EdgarClient, EdgarTransport, models

class Transport:
    call = forbidden
    search = forbidden
    describe = forbidden

client = EdgarClient(transport=Transport())
assert client.api_key is None
assert not any(name.startswith(("fastmcp", "edgar_api", "agent_gateway")) for name in sys.modules)
"""
    env = dict(os.environ)
    env["PYTHONPATH"] = str(source_root)
    env["EDGAR_API_KEY"] = "must-not-be-read"
    subprocess.run([sys.executable, "-c", script], env=env, check=True, capture_output=True)
