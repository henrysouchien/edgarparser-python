"""Producer-owned SDK operation and hosted HTTP contract mapping.

This inventory describes package capabilities, not runtime grants or code
exposure. Injected transports own the effective invocation/discovery catalog.
The docs generator derives SDK-backed tool-manifest contract versions here;
edit these declarations, then run scripts/gen_docs_reference.py.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SDKMethodSpec:
    sdk_method: str
    tool_name: str
    api_method: str
    api_path: str
    contract_version: str
    required_params: tuple[str, ...] = ()
    optional_params: tuple[str, ...] = ()
    path_params: tuple[str, ...] = ()
    body_params: tuple[str, ...] = ()
    bridge_list_params: tuple[str, ...] = ()


SDK_METHODS: tuple[SDKMethodSpec, ...] = (
    SDKMethodSpec(
        sdk_method="get_financials",
        tool_name="get_financials",
        api_method="GET",
        api_path="/api/financials",
        contract_version="2.1.0",
        required_params=("ticker", "year", "quarter"),
        optional_params=("full_year_mode", "source"),
    ),
    SDKMethodSpec(
        sdk_method="get_metric",
        tool_name="get_metric",
        api_method="GET",
        api_path="/api/metric",
        contract_version="2.1.0",
        required_params=("ticker", "year", "quarter", "metric_name"),
        optional_params=("full_year_mode", "source", "date_type", "role"),
        bridge_list_params=("role",),
    ),
    SDKMethodSpec(
        sdk_method="get_metric_series",
        tool_name="get_metric_series",
        api_method="GET",
        api_path="/api/metric/series",
        contract_version="2.2.0",
        required_params=("ticker", "metric_name", "end_year", "end_quarter"),
        optional_params=(
            "periods",
            "full_year_mode",
            "source",
            "date_type",
            "include_equivalents",
            "cached_only",
            "role",
            "axis_key",
        ),
        bridge_list_params=("role",),
    ),
    SDKMethodSpec(
        sdk_method="list_metrics",
        tool_name="list_metrics",
        api_method="GET",
        api_path="/api/financials/list_metrics",
        contract_version="1.2.0",
        required_params=("ticker", "year", "quarter"),
        optional_params=(
            "full_year_mode",
            "source",
            "date_type",
            "limit",
            "include_values",
        ),
    ),
    SDKMethodSpec(
        sdk_method="search_metrics",
        tool_name="search_metrics",
        api_method="GET",
        api_path="/api/financials/search_metrics",
        contract_version="1.2.0",
        required_params=("ticker", "year", "quarter", "query"),
        optional_params=(
            "full_year_mode",
            "source",
            "date_type",
            "role",
            "limit",
            "include_values",
        ),
        bridge_list_params=("role",),
    ),
    SDKMethodSpec(
        sdk_method="get_statement",
        tool_name="get_statement",
        api_method="GET",
        api_path="/api/statement",
        contract_version="2.0.0",
        required_params=("ticker", "statement"),
        optional_params=(
            "year",
            "quarter",
            "full_year_mode",
            "period_from",
            "period_to",
            "source",
            "date_type",
        ),
    ),
    SDKMethodSpec(
        sdk_method="get_filings",
        tool_name="get_filings",
        api_method="GET",
        api_path="/api/filings",
        contract_version="1.1.0",
        required_params=("ticker",),
        optional_params=(
            "year",
            "quarter",
            "source",
            "forms",
            "fiscal_years",
            "as_of",
            "filed_after",
        ),
    ),
    SDKMethodSpec(
        sdk_method="get_filing_document",
        tool_name="get_filing_document",
        api_method="GET",
        api_path="/api/filing/document",
        contract_version="1.1.0",
        optional_params=(
            "ticker",
            "year",
            "quarter",
            "source",
            "accession",
            "cik",
            "form_type",
            "primary_document",
            "sections",
            "char_start",
            "char_end",
            "max_chars",
        ),
    ),
    SDKMethodSpec(
        sdk_method="search_filing_text",
        tool_name="search_filing_text",
        api_method="GET",
        api_path="/api/filing/text/search",
        contract_version="1.1.0",
        required_params=("ticker", "year", "quarter", "query"),
        optional_params=("source",),
    ),
    SDKMethodSpec(
        sdk_method="warm_metric_cache",
        tool_name="warm_metric_cache",
        api_method="POST",
        api_path="/api/warm",
        contract_version="1.0.0",
        body_params=("items",),
    ),
    SDKMethodSpec(
        sdk_method="warm_metric_cache_status",
        tool_name="warm_metric_cache_status",
        api_method="GET",
        api_path="/api/warm/{job_id}",
        contract_version="1.0.0",
        path_params=("job_id",),
    ),
    SDKMethodSpec(
        "get_filing_facts", "get_filing_facts", "POST", "/api/filing/facts/query",
        "1.6.0",
    ),
    SDKMethodSpec(
        "get_filing_fact_inventory", "get_filing_fact_inventory", "POST",
        "/api/filing/facts/inventory", "1.0.0",
        required_params=("issuer", "accession", "fetch_policy"),
        optional_params=("query", "limit", "offset"),
    ),
    SDKMethodSpec(
        "get_concept", "get_concept", "GET", "/api/concept", "2.0.0",
        required_params=("ticker", "year", "quarter", "concept_name"),
        optional_params=("full_year_mode", "source", "date_type"),
    ),
    SDKMethodSpec(
        "compare_concept", "compare_concept", "POST", "/api/concept/compare", "2.0.0",
        body_params=("full_year_mode", "source", "date_type", "ticker_periods"),
    ),
    SDKMethodSpec(
        "concept_trend", "concept_trend", "GET", "/api/concept/trend", "2.0.0",
        required_params=("ticker", "concept_name", "period_from", "period_to"),
        optional_params=("source", "date_type"),
    ),
    SDKMethodSpec(
        "cite_concept", "cite_concept", "POST", "/api/concept/cite", "2.0.0",
        body_params=("full_year_mode", "source", "date_type", "narrative_sources",
                     "include_extractions", "max_narrative_spans_per_source",
                     "allow_stale_extractions"),
    ),
    SDKMethodSpec(
        "get_event_filings", "get_event_filings", "GET", "/api/filings/events", "1.0.0",
        optional_params=("ticker", "cik", "filing_date_from", "filing_date_to",
                         "form_types", "query", "related_tickers", "limit", "sort_order"),
    ),
    SDKMethodSpec(
        "describe_filing", "describe_filing", "GET", "/api/filing/describe", "1.0.1",
        required_params=("ticker", "year", "quarter"), optional_params=("source",),
    ),
    SDKMethodSpec(
        "get_filing_sections", "get_filing_sections", "GET", "/api/sections", "1.2.1",
        required_params=("ticker", "year", "quarter"),
        optional_params=("sections", "source", "format", "max_words", "include_tables", "fallback"),
    ),
    SDKMethodSpec(
        "get_filing_cover_facts", "get_filing_cover_facts", "GET", "/api/filing/cover-facts",
        "1.0.0", required_params=("ticker", "year", "quarter"),
        optional_params=("fact_name",),
    ),
    SDKMethodSpec(
        "get_filing_tables", "get_filing_tables", "GET", "/api/tables", "1.0.0",
        required_params=("ticker", "year", "quarter"),
        optional_params=("section", "table_id", "source", "accession"),
    ),
    SDKMethodSpec(
        "search_filing_tables", "search_filing_tables", "GET", "/api/tables/search", "1.0.0",
        required_params=("ticker",),
        optional_params=("description", "table_type", "period_from", "period_to",
                         "form_type", "source", "section_key", "limit"),
    ),
    SDKMethodSpec(
        "compare_filing_tables", "compare_filing_tables", "POST", "/api/tables/compare", "1.0.0",
        body_params=("description", "table_type", "period_from", "period_to", "form_type",
                     "source", "section_key", "include_full_tables", "limit_per_ticker",
                     "offset", "page_size"),
    ),
    SDKMethodSpec(
        "search_extractions", "search_extractions", "GET", "/api/extractions/search", "1.0.0",
        required_params=("ticker", "schema", "period_from", "period_to"),
        optional_params=("class_", "form_type", "source", "attributes",
                         "allow_stale", "include_candidates", "limit"),
    ),
    SDKMethodSpec(
        "get_extraction_series", "get_extraction_series", "GET", "/api/extractions/series", "1.0.0",
        required_params=("ticker", "schema", "period_from", "period_to"),
        optional_params=("class_", "form_type", "source", "attributes", "allow_stale",
                         "include_candidates", "include_hits", "limit_hits_per_period"),
    ),
    SDKMethodSpec(
        "list_extraction_schemas", "list_extraction_schemas", "GET", "/api/documents/schemas", "1.0.0",
    ),
    SDKMethodSpec(
        "get_operational_kpi_driver_rows", "get_operational_kpi_driver_rows", "GET",
        "/api/operational-kpis/drivers", "2.2.0",
        required_params=("ticker", "year", "quarter"),
        optional_params=("source", "topic", "filter_to_topic", "include_non_numeric"),
    ),
    SDKMethodSpec(
        "read_statement", "read_statement", "GET", "/api/reported/statement", "1.0.0",
        required_params=("ticker", "period"),
        optional_params=("statement", "source", "accession", "calc", "page"),
    ),
    SDKMethodSpec(
        "read_line_item", "read_line_item", "GET", "/api/reported/line_item", "1.0.0",
        required_params=("ticker", "line", "periods"),
        optional_params=("source", "page", "line_offset"),
    ),
    SDKMethodSpec(
        "find_line_items", "find_line_items", "GET", "/api/reported/find_line_items",
        "1.0.0",
        required_params=("ticker", "period", "query"),
        optional_params=("limit", "source"),
    ),
)

SDK_METHODS_BY_NAME = {spec.sdk_method: spec for spec in SDK_METHODS}
