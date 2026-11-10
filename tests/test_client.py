from __future__ import annotations

import pytest

from edgarparser import DEFAULT_BASE_URL, DEFAULT_TIMEOUT, EdgarClient, EdgarError, __version__


class RecordingSession:
    def __init__(self) -> None:
        self.closed = False

    def close(self) -> None:
        self.closed = True


def test_client_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EDGAR_API_KEY", raising=False)

    client = EdgarClient()

    assert client.base_url == DEFAULT_BASE_URL
    assert client.timeout == DEFAULT_TIMEOUT
    assert client.headers() == {"User-Agent": f"edgarparser-sdk/{__version__}"}
    assert "api_key=<unset>" in repr(client)


def test_client_reads_env_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EDGAR_API_KEY", "secret-key")

    client = EdgarClient()

    assert client.headers()["Authorization"] == "Bearer secret-key"
    assert "secret-key" not in repr(client)
    assert "api_key=<set>" in repr(client)


def test_explicit_api_key_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EDGAR_API_KEY", "env-key")

    client = EdgarClient(api_key="explicit-key")

    assert client.headers()["Authorization"] == "Bearer explicit-key"
    assert "explicit-key" not in repr(client)


def test_base_url_is_normalized() -> None:
    client = EdgarClient(api_key="x", base_url="https://api.example.com/")

    assert client.base_url == "https://api.example.com"


def test_client_validates_base_url_and_timeout() -> None:
    with pytest.raises(ValueError, match="base_url"):
        EdgarClient(base_url="")
    with pytest.raises(ValueError, match="timeout"):
        EdgarClient(timeout=0)


def test_client_close_is_idempotent() -> None:
    client = EdgarClient(api_key="x")
    client.close()
    client.close()


def test_client_does_not_close_injected_session() -> None:
    session = RecordingSession()

    client = EdgarClient(api_key="x", session=session)  # type: ignore[arg-type]
    client.close()

    assert session.closed is False


def test_context_manager_rejects_requests_after_exit() -> None:
    with EdgarClient(api_key="x") as client:
        pass

    with pytest.raises(EdgarError, match="client is closed"):
        client.get_financials("AAPL", year=2025, quarter=1)


class LifetimeTransport:
    def __init__(self) -> None:
        self.closed = False
        self.calls = 0

    def call(self, operation: str, arguments: object) -> object:
        self.calls += 1
        raise AssertionError("construction or closed client attempted invocation")

    def search(self, query: str) -> list[dict[str, object]]:
        raise AssertionError("construction or closed client attempted discovery")

    def describe(self, operation: str) -> dict[str, object]:
        raise AssertionError("construction or closed client attempted discovery")

    def close(self) -> None:
        self.closed = True


def test_injected_transport_never_initializes_http_or_reads_secrets(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("injected client touched HTTP configuration")

    monkeypatch.setenv("EDGAR_API_KEY", "environment-secret")
    monkeypatch.setattr("edgarparser.client.os.getenv", forbidden)
    monkeypatch.setattr("edgarparser.client.requests.Session", forbidden)
    transport = LifetimeTransport()
    session = RecordingSession()
    with EdgarClient(
        api_key="explicit-secret", transport=transport, session=session,
        base_url="", timeout=0,
    ) as client:  # type: ignore[arg-type]
        assert client.api_key is None
        assert client._session is None
        assert "Authorization" not in client.headers()
        assert "secret" not in repr(client)
    client.close()
    assert transport.closed is False
    assert session.closed is False
    with pytest.raises(EdgarError, match="client is closed"):
        client.get_metric("AAPL", "Revenue", year=2024, quarter=4)
    with pytest.raises(EdgarError, match="client is closed"):
        client.search("metric")
    with pytest.raises(EdgarError, match="client is closed"):
        client.describe("get_metric")
    assert transport.calls == 0




def test_native_discovery_describes_installed_contract_and_close_names() -> None:
    client = EdgarClient(api_key="x")
    assert client.describe("get_metric")["api_path"] == "/api/metric"
    assert any(entry["operation"] == "get_concept" for entry in client.search("concept"))
    with pytest.raises(EdgarError, match="get_metric"):
        client.describe("get_metrik")
