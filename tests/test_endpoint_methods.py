from __future__ import annotations

from typing import Any, cast
from collections.abc import Mapping

import pytest

from edgarparser import EdgarClient, models


class FakeResponse:
    status_code = 200
    text = ""
    headers: dict[str, str] = {}
    url = "https://api.example.com"

    def __init__(self, payload: dict[str, Any] | None = None) -> None:
        self.payload = payload or {"status": "success"}

    def json(self) -> dict[str, Any]:
        return self.payload


class RecordingSession:
    def __init__(self, payload: dict[str, Any] | None = None) -> None:
        self.payload = payload if payload is not None else {"ok": True}
        self.calls: list[dict[str, Any]] = []

    def request(self, method: str, url: str, **kwargs: Any) -> FakeResponse:
        self.calls.append({"method": method, "url": url, **kwargs})
        return FakeResponse(self.payload)

    def close(self) -> None:
        pass


def _client() -> tuple[EdgarClient, RecordingSession]:
    session = RecordingSession()
    client = EdgarClient(
        api_key="x",
        base_url="https://api.example.com/",
        session=session,  # type: ignore[arg-type]
    )
    return client, session


def _call(session: RecordingSession) -> dict[str, Any]:
    assert len(session.calls) == 1
    return session.calls[0]


def test_get_financials() -> None:
    client, session = _client()

    assert client.get_financials("AAPL", year=2025, quarter=1) == {"ok": True}

    call = _call(session)
    assert call["method"] == "GET"
    assert call["url"] == "https://api.example.com/api/financials"
    assert call["params"] == {
        "ticker": "AAPL",
        "year": 2025,
        "quarter": 1,
        "full_year_mode": False,
        "source": "auto",
    }


def test_get_metric_omits_none_optional_params() -> None:
    client, session = _client()

    client.get_metric(
        "AAPL",
        "Revenue",
        year=2025,
        quarter=1,
        role="income_statement",
    )

    assert _call(session)["params"] == {
        "ticker": "AAPL",
        "year": 2025,
        "quarter": 1,
        "metric_name": "Revenue",
        "full_year_mode": False,
        "source": "auto",
        "role": "income_statement",
    }


def test_get_metric_series_supports_equivalence_role_and_axis() -> None:
    client, session = _client()

    client.get_metric_series(
        "AAPL",
        "Revenue",
        end_year=2025,
        end_quarter=1,
        include_equivalents=True,
        role="income_statement",
        axis_key="ProductAxis",
    )

    assert _call(session)["params"] == {
        "ticker": "AAPL",
        "metric_name": "Revenue",
        "end_year": 2025,
        "end_quarter": 1,
        "periods": 8,
        "full_year_mode": False,
        "source": "auto",
        "include_equivalents": True,
        "cached_only": False,
        "role": "income_statement",
        "axis_key": "ProductAxis",
    }


def test_list_metrics() -> None:
    client, session = _client()

    client.list_metrics(
        "AAPL",
        year=2025,
        quarter=1,
        date_type="Q",
        limit=25,
        include_values=False,
    )

    assert _call(session)["url"] == "https://api.example.com/api/financials/list_metrics"
    assert _call(session)["params"] == {
        "ticker": "AAPL",
        "year": 2025,
        "quarter": 1,
        "full_year_mode": False,
        "source": "auto",
        "date_type": "Q",
        "limit": 25,
        "include_values": False,
    }


def test_search_metrics_supports_repeated_role_values() -> None:
    client, session = _client()

    client.search_metrics(
        "AAPL",
        "revenue",
        year=2025,
        quarter=1,
        role=("income_statement", "cash_flow_statement"),
    )

    assert _call(session)["params"]["role"] == [
        "income_statement",
        "cash_flow_statement",
    ]
    assert _call(session)["url"] == "https://api.example.com/api/financials/search_metrics"


def test_search_metrics_accepts_single_role_string() -> None:
    client, session = _client()

    client.search_metrics(
        "AAPL",
        "revenue",
        year=2025,
        quarter=1,
        role="income_statement",
    )

    assert _call(session)["params"]["role"] == "income_statement"


def test_get_statement_supports_range_mode() -> None:
    client, session = _client()

    client.get_statement(
        "AAPL",
        "income",
        period_from="FY2023",
        period_to="FY2025",
        date_type="FY",
    )

    assert _call(session)["params"] == {
        "ticker": "AAPL",
        "statement": "income",
        "full_year_mode": False,
        "period_from": "FY2023",
        "period_to": "FY2025",
        "source": "auto",
        "date_type": "FY",
    }


def test_get_filings() -> None:
    client, session = _client()

    client.get_filings("AAPL", year=2025, quarter=1, source="auto")

    assert _call(session)["url"] == "https://api.example.com/api/filings"
    assert _call(session)["params"] == {
        "ticker": "AAPL",
        "year": 2025,
        "quarter": 1,
        "source": "auto",
    }


def test_get_filings_annual_mode_forwards_annual_params_without_year_quarter() -> None:
    client, session = _client()

    client.get_filings(
        "PAYC",
        forms=["10-K", "10-K/A"],
        fiscal_years=(2023, 2024),
        as_of="2026-01-01",
        filed_after="2024-02-15",
    )

    assert _call(session)["params"] == {
        "ticker": "PAYC",
        "source": "auto",
        "forms": ["10-K", "10-K/A"],
        "fiscal_years": [2023, 2024],
        "as_of": "2026-01-01",
        "filed_after": "2024-02-15",
    }


def test_get_filing_document_supports_accession_and_slice_params() -> None:
    client, session = _client()

    client.get_filing_document(
        ticker="AAPL",
        accession="0000320193-25-000073",
        cik="320193",
        form_type="10-Q",
        primary_document="aapl-20250329.htm",
        sections="item_2",
        char_start=10,
        char_end=100,
    )

    assert _call(session)["params"] == {
        "ticker": "AAPL",
        "source": "auto",
        "accession": "0000320193-25-000073",
        "cik": "320193",
        "form_type": "10-Q",
        "primary_document": "aapl-20250329.htm",
        "sections": "item_2",
        "char_start": 10,
        "char_end": 100,
        "max_chars": 200000,
    }


def test_search_filing_text() -> None:
    client, session = _client()

    client.search_filing_text("AAPL", "risk", year=2025, quarter=1)

    assert _call(session)["url"] == "https://api.example.com/api/filing/text/search"
    assert _call(session)["params"] == {
        "ticker": "AAPL",
        "year": 2025,
        "quarter": 1,
        "source": "auto",
        "query": "risk",
    }


def test_warm_metric_cache_single_item() -> None:
    client, session = _client()

    client.warm_metric_cache(ticker="AAPL", year=2025, quarter=1, full_year_mode=True)

    assert _call(session)["method"] == "POST"
    assert _call(session)["url"] == "https://api.example.com/api/warm"
    assert _call(session)["json"] == {
        "items": [
            {
                "ticker": "AAPL",
                "year": 2025,
                "quarter": 1,
                "full_year_mode": True,
            }
        ]
    }


def test_warm_metric_cache_batch_items() -> None:
    client, session = _client()

    client.warm_metric_cache(
        [
            {"ticker": "AAPL", "year": 2025, "quarter": 1, "full_year_mode": False},
            {"ticker": "MSFT", "year": 2025, "quarter": 1, "full_year_mode": False},
        ]
    )

    assert _call(session)["json"] == {
        "items": [
            {"ticker": "AAPL", "year": 2025, "quarter": 1, "full_year_mode": False},
            {"ticker": "MSFT", "year": 2025, "quarter": 1, "full_year_mode": False},
        ]
    }


def test_warm_metric_cache_requires_items_or_single_scope() -> None:
    client, _session = _client()

    try:
        client.warm_metric_cache()
    except ValueError as exc:
        assert "provide items" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_warm_metric_cache_status() -> None:
    client, session = _client()

    client.warm_metric_cache_status("job/123?x=1")

    assert _call(session)["method"] == "GET"
    assert _call(session)["url"] == (
        "https://api.example.com/api/warm/job%2F123%3Fx%3D1"
    )
    assert _call(session)["params"] == {}


REVENUE_SELECTOR = {
    "id": "revenue", "qname": "us-gaap:Revenue",
    "occurrence": "primary_statement_aggregate",
    "period": {"kind": "duration", "start": "2023-10-01", "end": "2024-09-28"},
}


READ_CASES = [
    ("get_filing_facts", {"issuer": {"ticker": "AAPL"}, "accession": "0000320193-24-000123",
                         "selectors": [REVENUE_SELECTOR],
                         "fetch_policy": "cache_only"}, "/api/filing/facts/query"),
    ("get_filing_fact_inventory", {"issuer": {"ticker": "AAPL"},
                                  "accession": "0000320193-24-000123",
                                  "fetch_policy": "cache_only", "query": "Revenue",
                                  "limit": 25, "offset": 50},
     "/api/filing/facts/inventory"),
    ("get_concept", {"ticker": "AAPL", "concept_name": "revenue", "year": 2024,
                     "quarter": 4}, "/api/concept"),
    ("compare_concept", {"concept_name": "revenue", "tickers": ["AAPL", "MSFT"],
                         "year": 2024, "quarter": 4}, "/api/concept/compare"),
    ("concept_trend", {"ticker": "AAPL", "concept_name": "revenue",
                       "period_from": "2023-FY", "period_to": "2024-FY"}, "/api/concept/trend"),
    ("cite_concept", {"ticker": "AAPL", "concept_name": "revenue", "year": 2024,
                      "quarter": 4}, "/api/concept/cite"),
    ("get_event_filings", {"ticker": "AAPL", "form_types": ["8-K", "425"],
                           "related_tickers": ["MSFT"]}, "/api/filings/events"),
    ("describe_filing", {"ticker": "AAPL", "year": 2024, "quarter": 4}, "/api/filing/describe"),
    ("get_filing_sections", {"ticker": "AAPL", "year": 2024, "quarter": 4,
                             "sections": ["item_1", "item_7"], "max_words": None}, "/api/sections"),
    ("get_filing_cover_facts", {"ticker": "AAPL", "year": 2024, "quarter": 4},
     "/api/filing/cover-facts"),
    ("get_filing_tables", {"ticker": "AAPL", "year": 2024, "quarter": 4,
                           "table_id": "item_8_table_1"}, "/api/tables"),
    ("search_filing_tables", {"ticker": "AAPL", "description": "Revenue"}, "/api/tables/search"),
    ("compare_filing_tables", {"tickers": ["AAPL", "MSFT"], "description": "Revenue"},
     "/api/tables/compare"),
    ("search_extractions", {"ticker": "AAPL", "schema": "operational_kpis",
                            "period_from": "2023-FY", "period_to": "2024-FY",
                            "class_": ["metric", "growth"], "attributes": {"segment": ["US", "EU"]}},
     "/api/extractions/search"),
    ("get_extraction_series", {"ticker": "AAPL", "schema": "operational_kpis",
                               "period_from": "2023-FY", "period_to": "2024-FY",
                               "class_": "metric", "attributes": {"segment": "US"}},
     "/api/extractions/series"),
    ("list_extraction_schemas", {}, "/api/documents/schemas"),
    ("get_operational_kpi_driver_rows", {"ticker": "AAPL", "year": 2024, "quarter": 4,
                                        "topic": "subscribers"}, "/api/operational-kpis/drivers"),
]


@pytest.mark.parametrize("operation,arguments,path", READ_CASES)
def test_expanded_reads_use_canonical_http_contract(
    operation: str, arguments: dict[str, Any], path: str,
) -> None:
    client, session = _client()
    getattr(client, operation)(**arguments, timeout=7)
    request = _call(session)
    assert request["url"] == "https://api.example.com" + path
    assert request["timeout"] == 7
    if operation in {"get_filing_facts", "get_filing_fact_inventory", "compare_concept", "cite_concept", "compare_filing_tables"}:
        assert request["method"] == "POST"
        payload = request["json"]
    else:
        assert request["method"] == "GET"
        payload = request["params"]
    expected = dict(arguments)
    if operation in {"get_filing_facts", "get_filing_fact_inventory"}:
        expected["filing"] = {"accession": expected.pop("accession")}
        assert "accession" not in payload
    if operation == "get_filing_sections":
        expected["sections"] = "item_1,item_7"
        expected["max_words"] = "none"
    if operation in {"search_extractions", "get_extraction_series"}:
        classes = expected.pop("class_")
        expected["class"] = classes if isinstance(classes, str) else ",".join(classes)
        expected.update({f"attr.{key}": value for key, value in expected.pop("attributes").items()})
        assert "attributes" not in payload
        assert "class_" not in payload
    assert all(payload[key] == value for key, value in expected.items())
    assert "rebuild_index" not in payload
    assert "timeout" not in payload




def test_get_filing_fact_inventory_forwards_stated_bounds_and_result() -> None:
    inventory = {
        "contract_version": "filing_fact_inventory.v1",
        "entries": [{"qname": {"lexical_qname": "us-gaap:Revenues"}}],
        "total_qnames": 1,
    }
    session = RecordingSession(inventory)
    client = EdgarClient(
        api_key="x",
        base_url="https://api.example.com/",
        session=session,  # type: ignore[arg-type]
    )

    result = client.get_filing_fact_inventory(
        {"ticker": "AAPL"},
        "0000320193-24-000123",
        fetch_policy="allow_fetch",
        query="  Cash  ",
        limit=10,
        offset=0,
    )

    assert result is inventory
    assert result["entries"][0]["qname"]["lexical_qname"] == "us-gaap:Revenues"
    assert _call(session)["json"] == {
        "issuer": {"ticker": "AAPL"},
        "filing": {"accession": "0000320193-24-000123"},
        "fetch_policy": "allow_fetch",
        "query": "  Cash  ",
        "limit": 10,
        "offset": 0,
    }
    assert _call(session)["method"] == "POST"
    assert _call(session)["url"] == "https://api.example.com/api/filing/facts/inventory"


def test_get_filing_fact_inventory_omits_unstated_page() -> None:
    client, session = _client()

    client.get_filing_fact_inventory(
        {"ticker": "AAPL"},
        "0000320193-24-000123",
        fetch_policy="cache_only",
    )

    payload = _call(session)["json"]
    assert payload == {
        "issuer": {"ticker": "AAPL"},
        "filing": {"accession": "0000320193-24-000123"},
        "fetch_policy": "cache_only",
    }


def test_get_filing_facts_forwards_role_index_flags() -> None:
    client, session = _client()

    client.get_filing_facts(
        {"ticker": "AAPL"},
        "0000320193-24-000123",
        fetch_policy="cache_only",
        roles_only=True,
        include_roles=True,
    )

    payload = _call(session)["json"]
    assert payload["selectors"] == []
    assert payload["roles_only"] is True
    assert payload["include_roles"] is True
    assert payload["filing"] == {"accession": "0000320193-24-000123"}

    with pytest.raises(ValueError, match="omit selectors"):
        client.get_filing_facts(
            {"ticker": "AAPL"},
            "0000320193-24-000123",
            [REVENUE_SELECTOR],
            fetch_policy="cache_only",
            roles_only=True,
        )


class ArgumentTransport:
    def __init__(self, payload: object = None) -> None:
        self.payload = payload
        self.calls: list[tuple[str, dict[str, object]]] = []

    def call(self, operation: str, arguments: Mapping[str, object]) -> object:
        self.calls.append((operation, dict(arguments)))
        return self.payload

    def search(self, query: str) -> list[dict[str, object]]:
        raise AssertionError("argument normalization must not perform discovery")

    def describe(self, operation: str) -> dict[str, object]:
        raise AssertionError("argument normalization must not perform discovery")


@pytest.fixture
def driver_rows_v2() -> models.KpiDriverRowsV2:
    locator: models.KpiLocator = {
        "accession": "0000320193-24-000123", "section": "item_7",
        "table_id": "operating_metrics", "row": 0, "column": 1,
        "span": "Subscribers (in millions): 2024 12.34567890123456789",
    }
    period: models.TypedPeriod = {
        "fiscal_year": 2024, "period_type": "annual", "temporal_kind": "instant",
        "period_end": "2024-09-28", "period_start": None, "quarter": None,
        "inferred": False,
    }
    quantity: models.TypedKpiObservation = {
        "observation_id": "subscribers-2024", "metric_name": "Subscribers",
        "series": {
            "issuer_series_key": "aapl:subscribers", "canonical_role": "operating.subscribers",
            "match_basis": "approved_binding", "binding_ref": "aapl:subscribers:approved",
        },
        "period": period,
        "value": {
            "kind": "quantity",
            "measure": {
                "unit": "count", "observation_basis": "period_end",
                "currency": None, "counted_entity": "subscriber",
            },
            "canonical_value": "12345678.90123456789", "presentation_scale": "millions",
            "scale_provenance": "row_label", "scale_evidence": "Subscribers (in millions)",
        },
        "value_raw": "12.34567890123456789", "locator": locator,
        "additional_locators": [{**locator, "table_id": None, "row": None, "column": None}],
        "dimensions": {"geography": "US"}, "value_semantic": "level",
        "grounded": True, "calculation_ready": True, "lane": "table", "notes": [],
    }
    date_observation: models.TypedKpiObservation = {
        **quantity,
        "observation_id": "launch-date", "metric_name": "Launch date",
        "series": {
            "issuer_series_key": "aapl:launch-date", "canonical_role": None,
            "match_basis": "issuer_specific", "binding_ref": None,
        },
        "value": {"kind": "date", "value": "2024-10-01"},
        "value_raw": "October 1, 2024", "calculation_ready": False, "lane": "prose",
    }
    gap_observation: models.TypedKpiObservation = {
        **quantity,
        "observation_id": "subscribers-unresolved", "period": None,
        "value": {
            "kind": "gap", "reason": "unresolved_period",
            "detail": "The disclosure gives no reporting period.",
        },
        "value_raw": "12.3", "calculation_ready": False,
        "notes": ["The reporting period is unresolved."],
    }
    return {
        "contract_version": "edgar-operational-kpi-driver-rows.v2",
        "rows": [quantity, date_observation, gap_observation],
        "omitted_tables": [{
            "table_id": "unresolved_table", "section": "item_7", "stage": "canonicalizer",
            "reason": "unresolved_measure", "detail": "No counted entity is disclosed.",
        }],
        "lane_gaps": [{
            "lane": "prose", "reason": "reader_unavailable", "detail": "Reader unavailable.",
        }],
        "readers": [{
            "lane": "table", "reader_version": "kpi-reader.v1",
            "provider_name": "provider", "model_name": "reader-model",
        }],
    }


@pytest.mark.parametrize("injected", [False, True])
def test_operational_kpi_driver_rows_preserve_v2_payload(
    injected: bool, driver_rows_v2: models.KpiDriverRowsV2,
) -> None:
    arguments = {
        "ticker": "AAPL", "year": 2024, "quarter": 4, "source": "auto",
        "topic": "subscribers", "filter_to_topic": False, "include_non_numeric": True,
    }
    transport = ArgumentTransport(driver_rows_v2)
    session = RecordingSession(cast(dict[str, Any], driver_rows_v2))
    if injected:
        client = EdgarClient(transport=transport)
    else:
        client = EdgarClient(api_key="x", session=session)  # type: ignore[arg-type]
    result = client.get_operational_kpi_driver_rows(
        "AAPL", year=2024, quarter=4, topic="subscribers", include_non_numeric=True,
    )
    assert result is driver_rows_v2
    assert result["contract_version"] == "edgar-operational-kpi-driver-rows.v2"
    quantity = result["rows"][0]["value"]
    assert quantity["kind"] == "quantity"
    assert quantity["canonical_value"] == "12345678.90123456789"
    assert result["rows"][1]["value"] == {"kind": "date", "value": "2024-10-01"}
    assert result["rows"][2]["period"] is None
    assert result["rows"][2]["value"]["kind"] == "gap"
    assert result["omitted_tables"] == driver_rows_v2["omitted_tables"]
    assert result["lane_gaps"] == driver_rows_v2["lane_gaps"]
    assert result["readers"] == driver_rows_v2["readers"]
    if injected:
        assert transport.calls == [("get_operational_kpi_driver_rows", arguments)]
    else:
        request = _call(session)
        assert request["method"] == "GET"
        assert request["url"].endswith("/api/operational-kpis/drivers")
        assert request["params"] == arguments
        assert client.describe("get_operational_kpi_driver_rows")["contract_version"] == "2.2.0"


@pytest.mark.parametrize(
    "method,role,expected",
    [
        ("get_metric", "income_statement", ["income_statement"]),
        ("get_metric", "", [""]),
        ("get_metric", None, None),
        ("search_metrics", "income_statement", ["income_statement"]),
        ("search_metrics", ("income_statement", "cash_flow"), ["income_statement", "cash_flow"]),
        ("search_metrics", [], []),
        ("get_metric_series", "income_statement", ["income_statement"]),
        ("get_metric_series", "", [""]),
        ("get_metric_series", None, None),
    ],
)
def test_injected_role_normalization_does_not_change_http_serialization(
    method: str, role: Any, expected: list[str] | None,
) -> None:
    transport = ArgumentTransport()
    injected = EdgarClient(transport=transport)
    native, session = _client()
    if method == "get_metric_series":
        arguments = {
            "ticker": "AAPL", "metric_name": "Revenue", "end_year": 2024,
            "end_quarter": 4, "role": role, "include_equivalents": True,
        }
    else:
        arguments = {"ticker": "AAPL", "year": 2024, "quarter": 4, "role": role}
        arguments["metric_name" if method == "get_metric" else "query"] = "Revenue"
    getattr(injected, method)(**arguments, timeout=7)
    getattr(native, method)(**arguments, timeout=7)
    operation, operation_arguments = transport.calls[0]
    assert operation == method
    assert "timeout" not in operation_arguments
    http_arguments = _call(session)["params"]
    if role is None:
        assert "role" not in operation_arguments
        assert "role" not in http_arguments
    else:
        assert operation_arguments["role"] == expected
        assert http_arguments["role"] == (role if isinstance(role, str) else list(role))
    if method == "get_metric_series":
        assert operation_arguments["include_equivalents"] is True
        assert http_arguments["include_equivalents"] is True


@pytest.mark.parametrize(
    "operation,arguments",
    [
        ("get_filing_facts", {"issuer": {"ticker": "AAPL"},
                             "accession": "0000320193-24-000123",
                             "selectors": [REVENUE_SELECTOR], "fetch_policy": "cache_only"}),
        ("get_filing_sections", {"ticker": "AAPL", "year": 2024, "quarter": 4,
                                "sections": ["item_1", "item_7"], "max_words": None}),
        ("search_extractions", {"ticker": "AAPL", "schema": "operational_kpis",
                               "period_from": "2023-FY", "period_to": "2024-FY",
                               "class_": ["metric", "growth"],
                               "attributes": {"segment": ["US", "EU"]}}),
        ("warm_metric_cache_status", {"job_id": "job/123?x=1"}),
    ],
)
def test_injected_operation_arguments_are_not_http_wire_shapes(
    operation: str, arguments: dict[str, Any],
) -> None:
    transport = ArgumentTransport()
    client = EdgarClient(transport=transport)
    getattr(client, operation)(**arguments, timeout=7)
    emitted_operation, emitted = transport.calls[0]
    assert emitted_operation == operation
    assert all(emitted[key] == value for key, value in arguments.items())
    assert "filing" not in emitted
    assert "class" not in emitted
    assert "attr.segment" not in emitted
    assert "timeout" not in emitted


def test_injected_inventory_returns_transport_payload_unchanged() -> None:
    inventory = {
        "contract_version": "filing_fact_inventory.v1",
        "entries": [{"qname": {"lexical_qname": "us-gaap:Assets"}}],
    }
    transport = ArgumentTransport(inventory)
    client = EdgarClient(transport=transport)

    result = client.get_filing_fact_inventory(
        {"ticker": "AAPL"},
        "0000320193-24-000123",
        fetch_policy="cache_only",
        query="Assets",
        offset=0,
    )

    assert result is inventory
    assert transport.calls == [(
        "get_filing_fact_inventory",
        {
            "issuer": {"ticker": "AAPL"},
            "accession": "0000320193-24-000123",
            "fetch_policy": "cache_only",
            "query": "Assets",
            "offset": 0,
        },
    )]


def test_read_statement_sends_period_and_omits_absent_optionals() -> None:
    payload = {
        "status": "success",
        "contract_version": "reported_statement.v1",
        "statements": [{"key": "income_statement"}],
    }
    session = RecordingSession(payload)
    client = EdgarClient(
        api_key="x", base_url="https://api.example.com/", session=session,  # type: ignore[arg-type]
    )

    result = client.read_statement("PCTY", "FY2026")

    assert result is payload
    call = _call(session)
    assert call["method"] == "GET"
    assert call["url"] == "https://api.example.com/api/reported/statement"
    assert call["params"] == {
        "ticker": "PCTY", "period": "FY2026", "source": "auto", "calc": False, "page": 1,
    }
    assert client.describe("read_statement")["contract_version"] == "1.0.0"


def test_read_statement_forwards_statement_accession_and_calc() -> None:
    client, session = _client()

    client.read_statement(
        "PCTY", "Q1 FY2027", statement="income_statement", source="filing",
        accession="0000320193-24-000123", calc=True, page=2,
    )

    assert _call(session)["params"] == {
        "ticker": "PCTY",
        "period": "Q1 FY2027",
        "statement": "income_statement",
        "source": "filing",
        "accession": "0000320193-24-000123",
        "calc": True,
        "page": 2,
    }


@pytest.mark.parametrize("injected", [False, True])
def test_read_line_item_repeats_line_and_returns_json_unchanged(injected: bool) -> None:
    payload = {
        "status": "success",
        "contract_version": "reported_line_item.v1",
        "lines": [{"handle": "us-gaap:Revenues"}],
    }
    lines = ["us-gaap:Revenues", "us-gaap:Assets"]
    arguments = {
        "ticker": "PCTY", "line": lines, "periods": "FY2022..FY2026",
        "source": "8k", "page": 2,
    }
    transport = ArgumentTransport(payload)
    session = RecordingSession(payload)
    if injected:
        client = EdgarClient(transport=transport)
    else:
        client = EdgarClient(
            api_key="x", base_url="https://api.example.com/", session=session,  # type: ignore[arg-type]
        )

    result = client.read_line_item(
        "PCTY", lines, "FY2022..FY2026", source="8k", page=2,
    )

    assert result is payload
    if injected:
        assert transport.calls == [("read_line_item", arguments)]
    else:
        request = _call(session)
        assert request["method"] == "GET"
        assert request["url"] == "https://api.example.com/api/reported/line_item"
        assert request["params"] == arguments


def test_read_line_item_single_string_is_one_repeated_line() -> None:
    client, session = _client()

    client.read_line_item("PCTY", "us-gaap:Revenues", "FY2026", source="filing")

    assert _call(session)["params"]["line"] == ["us-gaap:Revenues"]


@pytest.mark.parametrize("injected", [False, True])
def test_find_line_items_returns_json_unchanged(injected: bool) -> None:
    payload = {
        "status": "success",
        "contract_version": "reported_find_line_items.v1",
        "matches": [{"handle": "us-gaap:Revenues", "label": "Revenue"}],
    }
    arguments = {
        "ticker": "PCTY", "period": "FY2026", "query": "revenue",
        "limit": 20, "source": "auto",
    }
    transport = ArgumentTransport(payload)
    session = RecordingSession(payload)
    if injected:
        client = EdgarClient(transport=transport)
    else:
        client = EdgarClient(
            api_key="x", base_url="https://api.example.com/", session=session,  # type: ignore[arg-type]
        )

    result = client.find_line_items("PCTY", "FY2026", "revenue")

    assert result is payload
    if injected:
        assert transport.calls == [("find_line_items", arguments)]
    else:
        request = _call(session)
        assert request["method"] == "GET"
        assert request["url"] == "https://api.example.com/api/reported/find_line_items"
        assert request["params"] == arguments
        assert client.describe("find_line_items")["contract_version"] == "1.0.0"

