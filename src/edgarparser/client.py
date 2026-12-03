"""Typed EDGAR operations over hosted HTTP or a caller-owned transport."""

from __future__ import annotations

import os
from collections.abc import Mapping, Sequence
from types import TracebackType
from typing import Any, Literal, cast
from urllib.parse import quote

import requests

from . import models
from ._manifest import SDK_METHODS, SDK_METHODS_BY_NAME
from .transport import EdgarTransport
from .errors import (
    EdgarAPIError,
    EdgarAuthError,
    EdgarError,
    EdgarNotFoundError,
    EdgarRateLimitError,
    EdgarTimeoutError,
    EdgarTransportError,
    EdgarValidationError,
)

DEFAULT_BASE_URL = "https://www.edgarparser.com"
DEFAULT_TIMEOUT = 30.0
_REDACTED = "<redacted>"
_SECRET_FIELD_MARKERS = (
    "authorization",
    "api_key",
    "apikey",
    "cookie",
    "password",
    "token",
    "secret",
)


class EdgarClient:
    """Producer-owned EDGAR operations; injected transports own authorization."""

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        session: requests.Session | None = None,
        transport: EdgarTransport | None = None,
    ) -> None:
        self._transport = transport
        self._closed = False
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._session: requests.Session | None = None
        self._owns_session = False
        self.api_key: str | None = None
        if transport is not None:
            return

        if not base_url or not base_url.strip():
            raise ValueError("base_url must be a non-empty URL")
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        self.api_key = api_key if api_key is not None else os.getenv("EDGAR_API_KEY")
        self._session = session if session is not None else requests.Session()
        self._owns_session = session is None

    @property
    def user_agent(self) -> str:
        from . import __version__

        return f"edgarparser-sdk/{__version__}"

    def headers(self) -> dict[str, str]:
        headers = {"User-Agent": self.user_agent}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def get_financials(
        self,
        ticker: str,
        *,
        year: int,
        quarter: int,
        full_year_mode: bool = False,
        source: str = "auto",
        timeout: float | None = None,
    ) -> models.FinancialsResult:
        return self._invoke("get_financials", {
            "ticker": ticker,
            "year": year,
            "quarter": quarter,
            "full_year_mode": full_year_mode,
            "source": source,
        }, timeout=timeout)

    def get_metric(
        self,
        ticker: str,
        metric_name: str,
        *,
        year: int,
        quarter: int,
        full_year_mode: bool = False,
        source: str = "auto",
        date_type: str | None = None,
        role: str | None = None,
        timeout: float | None = None,
    ) -> models.MetricResult:
        return self._invoke("get_metric", self._clean_params(
            {
                "ticker": ticker,
                "year": year,
                "quarter": quarter,
                "metric_name": metric_name,
                "full_year_mode": full_year_mode,
                "source": source,
                "date_type": date_type,
                "role": role,
            }
        ), timeout=timeout)

    def get_metric_series(
        self,
        ticker: str,
        metric_name: str,
        *,
        end_year: int,
        end_quarter: int,
        periods: int = 8,
        full_year_mode: bool = False,
        source: str = "auto",
        date_type: str | None = None,
        include_equivalents: bool = False,
        cached_only: bool = False,
        role: str | None = None,
        axis_key: str | None = None,
        timeout: float | None = None,
    ) -> models.MetricSeriesResult:
        return self._invoke("get_metric_series", self._clean_params(
            {
                "ticker": ticker,
                "metric_name": metric_name,
                "end_year": end_year,
                "end_quarter": end_quarter,
                "periods": periods,
                "full_year_mode": full_year_mode,
                "source": source,
                "date_type": date_type,
                "include_equivalents": include_equivalents,
                "cached_only": cached_only,
                "role": role,
                "axis_key": axis_key,
            }
        ), timeout=timeout)

    def list_metrics(
        self,
        ticker: str,
        *,
        year: int,
        quarter: int,
        full_year_mode: bool = False,
        source: str = "auto",
        date_type: str | None = None,
        limit: int = 200,
        include_values: bool = True,
        timeout: float | None = None,
    ) -> models.ListMetricsResult:
        return self._invoke("list_metrics", self._clean_params(
            {
                "ticker": ticker,
                "year": year,
                "quarter": quarter,
                "full_year_mode": full_year_mode,
                "source": source,
                "date_type": date_type,
                "limit": limit,
                "include_values": include_values,
            }
        ), timeout=timeout)

    def search_metrics(
        self,
        ticker: str,
        query: str,
        *,
        year: int,
        quarter: int,
        full_year_mode: bool = False,
        source: str = "auto",
        date_type: str | None = None,
        role: str | Sequence[str] | None = None,
        limit: int = 20,
        include_values: bool = True,
        timeout: float | None = None,
    ) -> models.SearchMetricsResult:
        return self._invoke("search_metrics", self._clean_params(
            {
                "ticker": ticker,
                "year": year,
                "quarter": quarter,
                "query": query,
                "full_year_mode": full_year_mode,
                "source": source,
                "date_type": date_type,
                "role": self._role_values(role),
                "limit": limit,
                "include_values": include_values,
            }
        ), timeout=timeout)

    def get_statement(
        self,
        ticker: str,
        statement: str,
        *,
        year: int | None = None,
        quarter: int | None = None,
        full_year_mode: bool = False,
        period_from: str | None = None,
        period_to: str | None = None,
        source: str = "auto",
        date_type: str | None = None,
        timeout: float | None = None,
    ) -> models.StatementResult:
        return self._invoke("get_statement", self._clean_params(
            {
                "ticker": ticker,
                "statement": statement,
                "year": year,
                "quarter": quarter,
                "full_year_mode": full_year_mode,
                "period_from": period_from,
                "period_to": period_to,
                "source": source,
                "date_type": date_type,
            }
        ), timeout=timeout)

    def get_filings(
        self,
        ticker: str,
        *,
        year: int | None = None,
        quarter: int | None = None,
        source: str = "auto",
        forms: str | Sequence[str] | None = None,
        fiscal_years: str | int | Sequence[int | str] | None = None,
        as_of: str | None = None,
        filed_after: str | None = None,
        timeout: float | None = None,
    ) -> models.FilingsResult:
        """One fiscal period (``year`` + ``quarter``), or annual mode (``forms``).

        Annual mode lists every 10-K / 10-K/A with amendment edges
        (``restating_accessions``, ``restated_accession``); ``fiscal_years``,
        ``as_of`` and ``filed_after`` (``YYYY-MM-DD``) narrow it and it excludes
        ``year``/``quarter``.
        """
        return self._invoke("get_filings", {
            "ticker": ticker,
            "year": year,
            "quarter": quarter,
            "source": source,
            "forms": self._role_values(forms),
            "fiscal_years": (
                fiscal_years if fiscal_years is None or isinstance(fiscal_years, (str, int))
                else list(fiscal_years)
            ),
            "as_of": as_of,
            "filed_after": filed_after,
        }, timeout=timeout)

    def get_filing_document(
        self,
        *,
        ticker: str | None = None,
        year: int | None = None,
        quarter: int | None = None,
        source: str = "auto",
        accession: str | None = None,
        cik: str | None = None,
        form_type: str | None = None,
        primary_document: str | None = None,
        sections: str | None = None,
        char_start: int | None = None,
        char_end: int | None = None,
        max_chars: int = 200000,
        timeout: float | None = None,
    ) -> models.FilingDocumentResult:
        return self._invoke("get_filing_document", self._clean_params(
            {
                "ticker": ticker,
                "year": year,
                "quarter": quarter,
                "source": source,
                "accession": accession,
                "cik": cik,
                "form_type": form_type,
                "primary_document": primary_document,
                "sections": sections,
                "char_start": char_start,
                "char_end": char_end,
                "max_chars": max_chars,
            }
        ), timeout=timeout)

    def search_filing_text(
        self,
        ticker: str,
        query: str,
        *,
        year: int,
        quarter: int,
        source: str = "auto",
        timeout: float | None = None,
    ) -> models.FilingTextSearchResult:
        return self._invoke("search_filing_text", {
            "ticker": ticker,
            "year": year,
            "quarter": quarter,
            "source": source,
            "query": query,
        }, timeout=timeout)

    def warm_metric_cache(
        self,
        items: Sequence[Mapping[str, Any]] | None = None,
        *,
        ticker: str | None = None,
        year: int | None = None,
        quarter: int | None = None,
        full_year_mode: bool = False,
        timeout: float | None = None,
    ) -> models.WarmMetricCacheResult:
        payload_items = self._warm_items(
            items,
            ticker=ticker,
            year=year,
            quarter=quarter,
            full_year_mode=full_year_mode,
        )
        return self._invoke("warm_metric_cache", {"items": payload_items}, timeout=timeout)

    def warm_metric_cache_status(
        self,
        job_id: str,
        *,
        timeout: float | None = None,
    ) -> models.WarmMetricCacheStatusResult:
        if not job_id or not job_id.strip():
            raise ValueError("job_id must be non-empty")
        return self._invoke(
            "warm_metric_cache_status", {"job_id": job_id.strip()}, timeout=timeout
        )

    def get_filing_facts(
        self, issuer: Mapping[str, object], accession: str,
        selectors: Sequence[Mapping[str, object]] = (), *,
        fetch_policy: Literal["cache_only", "allow_fetch"],
        include_roles: bool = False,
        roles_only: bool = False,
        timeout: float | None = None,
    ) -> models.FilingFactsResult:
        """Read exact-QName facts, presentation cells, or the role index from one SEC accession."""
        if roles_only and selectors:
            raise ValueError("roles_only returns no cells; omit selectors")
        if not roles_only and not selectors:
            raise ValueError("at least one selector is required unless roles_only")
        payload: dict[str, object] = {
            "issuer": dict(issuer), "accession": accession,
            "selectors": [dict(selector) for selector in selectors],
            "fetch_policy": fetch_policy,
        }
        if include_roles:
            payload["include_roles"] = True
        if roles_only:
            payload["roles_only"] = True
        return self._invoke("get_filing_facts", payload, timeout=timeout)

    def get_filing_fact_inventory(
        self, issuer: Mapping[str, object], accession: str, *,
        fetch_policy: Literal["cache_only", "allow_fetch"],
        query: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        timeout: float | None = None,
    ) -> models.FilingFactInventoryResult:
        """Discover QNames one exact SEC accession materializes."""
        return self._invoke("get_filing_fact_inventory", {
            "issuer": dict(issuer),
            "accession": accession,
            "fetch_policy": fetch_policy,
            "query": query,
            "limit": limit,
            "offset": offset,
        }, timeout=timeout)

    def get_concept(
        self, ticker: str, concept_name: str, *, year: int, quarter: int,
        full_year_mode: bool = False, source: str = "auto",
        date_type: str | None = None, timeout: float | None = None,
    ) -> models.ConceptResult:
        """Resolve a registry-backed concept from cached filing facts."""
        return self._invoke("get_concept", {
            "ticker": ticker, "concept_name": concept_name, "year": year,
            "quarter": quarter, "full_year_mode": full_year_mode,
            "source": source, "date_type": date_type,
        }, timeout=timeout)

    def compare_concept(
        self, concept_name: str, tickers: Sequence[str], *, year: int, quarter: int,
        full_year_mode: bool = False, source: str = "auto",
        date_type: str | None = None,
        ticker_periods: Mapping[str, Mapping[str, object]] | None = None,
        timeout: float | None = None,
    ) -> models.CompareConceptResult:
        """Compare a cached concept, preserving caller ticker/period selection."""
        return self._invoke("compare_concept", {
            "concept_name": concept_name, "tickers": list(tickers), "year": year,
            "quarter": quarter, "full_year_mode": full_year_mode,
            "source": source, "date_type": date_type,
            "ticker_periods": (
                {ticker: dict(period) for ticker, period in ticker_periods.items()}
                if ticker_periods is not None else None
            ),
        }, timeout=timeout)

    def concept_trend(
        self, ticker: str, concept_name: str, *, period_from: str, period_to: str,
        source: str = "auto", date_type: str | None = None,
        timeout: float | None = None,
    ) -> models.ConceptTrendResult:
        """Read a cache-only concept series across YYYY-Qn/YYYY-FY periods."""
        return self._invoke("concept_trend", {
            "ticker": ticker, "concept_name": concept_name,
            "period_from": period_from, "period_to": period_to,
            "source": source, "date_type": date_type,
        }, timeout=timeout)

    def cite_concept(
        self, ticker: str, concept_name: str, *, year: int, quarter: int,
        full_year_mode: bool = False, source: str = "auto",
        date_type: str | None = None, narrative_sources: Sequence[str] | None = None,
        include_extractions: bool = False, max_narrative_spans_per_source: int = 5,
        allow_stale_extractions: bool = False, timeout: float | None = None,
    ) -> models.ConceptCitationResult:
        """Join a cached concept value to filing prose and cached extraction spans."""
        return self._invoke("cite_concept", {
            "ticker": ticker, "concept_name": concept_name, "year": year,
            "quarter": quarter, "full_year_mode": full_year_mode,
            "source": source, "date_type": date_type,
            "narrative_sources": list(narrative_sources) if narrative_sources is not None else None,
            "include_extractions": include_extractions,
            "max_narrative_spans_per_source": max_narrative_spans_per_source,
            "allow_stale_extractions": allow_stale_extractions,
        }, timeout=timeout)

    def get_event_filings(
        self, *, ticker: str | None = None, cik: str | None = None,
        filing_date_from: str | None = None, filing_date_to: str | None = None,
        form_types: Sequence[str] | None = None, query: str | None = None,
        related_tickers: Sequence[str] | None = None, limit: int = 50,
        sort_order: Literal["asc", "desc"] = "desc", timeout: float | None = None,
    ) -> models.EventFilingsResult:
        """Discover non-periodic SEC event filings by issuer, dates, forms or query."""
        return self._invoke("get_event_filings", {
            "ticker": ticker, "cik": cik, "filing_date_from": filing_date_from,
            "filing_date_to": filing_date_to,
            "form_types": list(form_types) if form_types is not None else None,
            "query": query,
            "related_tickers": list(related_tickers) if related_tickers is not None else None,
            "limit": limit, "sort_order": sort_order,
        }, timeout=timeout)

    def describe_filing(
        self, ticker: str, *, year: int, quarter: int,
        source: str = "auto", timeout: float | None = None,
    ) -> models.DescribeFilingResult:
        """Read cached availability across XBRL, sections, tables and extractions."""
        return self._invoke("describe_filing", {
            "ticker": ticker, "year": year, "quarter": quarter, "source": source,
        }, timeout=timeout)

    def get_filing_sections(
        self, ticker: str, *, year: int, quarter: int,
        sections: str | Sequence[str] | None = None, source: str | None = None,
        format: str = "summary", max_words: int | None = 3000,
        include_tables: bool = False, fallback: bool = False,
        timeout: float | None = None,
    ) -> models.FilingSectionsResult:
        """Read inline qualitative filing sections, optionally with embedded tables."""
        return self._invoke("get_filing_sections", {
            "ticker": ticker, "year": year, "quarter": quarter,
            "sections": self._role_values(sections), "source": source, "format": format,
            "max_words": max_words, "include_tables": include_tables, "fallback": fallback,
        }, timeout=timeout)

    def get_filing_cover_facts(
        self, ticker: str, *, year: int, quarter: int,
        fact_name: str = "EntityCommonStockSharesOutstanding",
        timeout: float | None = None,
    ) -> models.FilingCoverFactsResult:
        """Read exact cover-page DEI facts with their citation metadata."""
        return self._invoke("get_filing_cover_facts", {
            "ticker": ticker, "year": year, "quarter": quarter, "fact_name": fact_name,
        }, timeout=timeout)

    def get_filing_tables(
        self, ticker: str, *, year: int, quarter: int,
        section: str | None = None, table_id: str | None = None,
        source: str | None = None, accession: str | None = None,
        timeout: float | None = None,
    ) -> models.FilingTablesResult:
        """List filing tables or retrieve a table's full rows by exact table_id."""
        return self._invoke("get_filing_tables", {
            "ticker": ticker, "year": year, "quarter": quarter, "section": section,
            "table_id": table_id, "source": source, "accession": accession,
        }, timeout=timeout)

    def search_filing_tables(
        self, ticker: str, *, description: str | None = None,
        table_type: str | None = None, period_from: str | None = None,
        period_to: str | None = None, form_type: str | None = None,
        source: str = "auto", section_key: str | None = None, limit: int = 200,
        timeout: float | None = None,
    ) -> models.SearchFilingTablesResult:
        """Search cached cross-filing table metadata; does not request index rebuilding."""
        return self._invoke("search_filing_tables", {
            "ticker": ticker, "description": description, "table_type": table_type,
            "period_from": period_from, "period_to": period_to, "form_type": form_type,
            "source": source, "section_key": section_key, "limit": limit,
        }, timeout=timeout)

    def compare_filing_tables(
        self, tickers: Sequence[str], *, description: str | None = None,
        table_type: str | None = None, period_from: str | None = None,
        period_to: str | None = None, form_type: str | None = None,
        source: str = "auto", section_key: str | None = None,
        include_full_tables: bool = False, limit_per_ticker: int = 3,
        offset: int = 0, page_size: int | None = None,
        timeout: float | None = None,
    ) -> models.CompareFilingTablesResult:
        """Compare cached tables (opt-in hydrated rows), preserving ticker order."""
        params: dict[str, object] = {
            "tickers": list(tickers), "description": description, "table_type": table_type,
            "period_from": period_from, "period_to": period_to, "form_type": form_type,
            "source": source, "section_key": section_key,
            "include_full_tables": include_full_tables, "limit_per_ticker": limit_per_ticker,
        }
        if offset:
            params["offset"] = offset
        if page_size is not None:
            params["page_size"] = page_size
        return self._invoke("compare_filing_tables", params, timeout=timeout)

    def search_extractions(
        self, ticker: str, schema: str, *, period_from: str, period_to: str,
        class_: str | Sequence[str] | None = None, form_type: str | None = None,
        source: str = "auto", attributes: Mapping[str, str | Sequence[str]] | None = None,
        allow_stale: bool = False, include_candidates: bool = True, limit: int = 500,
        timeout: float | None = None,
    ) -> models.SearchExtractionsResult:
        """Search existing extraction spans by schema, period, class and attributes."""
        return self._invoke("search_extractions", {
            "ticker": ticker, "schema": schema, "period_from": period_from,
            "period_to": period_to, "class_": self._role_values(class_), "form_type": form_type,
            "source": source, "attributes": self._attribute_values(attributes),
            "allow_stale": allow_stale, "include_candidates": include_candidates, "limit": limit,
        }, timeout=timeout)

    def get_extraction_series(
        self, ticker: str, schema: str, *, period_from: str, period_to: str,
        class_: str | Sequence[str] | None = None, form_type: str | None = None,
        source: str = "auto", attributes: Mapping[str, str | Sequence[str]] | None = None,
        allow_stale: bool = False, include_candidates: bool = True,
        include_hits: bool = False, limit_hits_per_period: int = 50,
        timeout: float | None = None,
    ) -> models.ExtractionSeriesResult:
        """Read periodized counts and optional hits from existing extraction caches."""
        return self._invoke("get_extraction_series", {
            "ticker": ticker, "schema": schema, "period_from": period_from,
            "period_to": period_to, "class_": self._role_values(class_), "form_type": form_type,
            "source": source, "attributes": self._attribute_values(attributes),
            "allow_stale": allow_stale, "include_candidates": include_candidates,
            "include_hits": include_hits, "limit_hits_per_period": limit_hits_per_period,
        }, timeout=timeout)

    def list_extraction_schemas(
        self, *, timeout: float | None = None,
    ) -> models.ExtractionSchemasResult:
        """List producer document-extraction schema metadata."""
        return self._invoke("list_extraction_schemas", {}, timeout=timeout)

    def get_operational_kpi_driver_rows(
        self, ticker: str, *, year: int, quarter: int, source: str = "auto",
        topic: str | None = None, filter_to_topic: bool = False,
        include_non_numeric: bool = False, timeout: float | None = None,
    ) -> models.KpiDriverRowsV2:
        """Read typed V2 KPI observations, omissions, lane gaps and reader records."""
        return self._invoke("get_operational_kpi_driver_rows", {
            "ticker": ticker, "year": year, "quarter": quarter, "source": source,
            "topic": topic, "filter_to_topic": filter_to_topic,
            "include_non_numeric": include_non_numeric,
        }, timeout=timeout)

    def read_statement(
        self, ticker: str, period: str, *,
        statement: str | None = None,
        source: Literal["auto", "filing", "8k"] = "auto",
        accession: str | None = None,
        calc: bool = False,
        page: int = 1,
        timeout: float | None = None,
    ) -> models.ReadStatementResult:
        """Read one filing's index, or one statement or note as printed."""
        return self._invoke("read_statement", {
            "ticker": ticker, "period": period, "statement": statement,
            "source": source, "accession": accession, "calc": calc, "page": page,
        }, timeout=timeout)

    def read_line_item(
        self, ticker: str, line: str | Sequence[str], periods: str, *,
        source: Literal["auto", "filing", "8k"] = "auto",
        page: int = 1,
        line_offset: int = 0,
        timeout: float | None = None,
    ) -> models.ReadLineItemResult:
        """Read reported lines (paged by line_offset); HTTP repeats ``line`` once per value."""
        lines = [line] if isinstance(line, str) else list(line)
        params: dict[str, object] = {
            "ticker": ticker, "line": lines, "periods": periods,
            "source": source, "page": page,
        }
        if line_offset:
            params["line_offset"] = line_offset
        return self._invoke("read_line_item", params, timeout=timeout)

    def find_line_items(
        self, ticker: str, period: str, query: str, *,
        limit: int = 20,
        source: Literal["auto", "8k"] = "auto",
        timeout: float | None = None,
    ) -> models.FindLineItemsResult:
        """Resolve a phrase to the line handles one period prints."""
        return self._invoke("find_line_items", {
            "ticker": ticker, "period": period, "query": query,
            "limit": limit, "source": source,
        }, timeout=timeout)

    def search(self, query: str) -> list[dict[str, object]]:
        """Search the current transport catalog (native HTTP: installed SDK contract)."""
        self._ensure_open()
        if self._transport is not None:
            return self._transport.search(query)
        terms = query.casefold().split()
        return [
            self.describe(spec.tool_name) for spec in SDK_METHODS
            if all(term in (spec.tool_name + " " + (
                getattr(self, spec.sdk_method).__doc__ or ""
            )).casefold() for term in terms)
        ]

    def describe(self, operation: str) -> dict[str, object]:
        """Describe using current transport authority; never cache grants locally."""
        self._ensure_open()
        if self._transport is not None:
            return self._transport.describe(operation)
        import inspect
        from difflib import get_close_matches

        try:
            spec = SDK_METHODS_BY_NAME[operation]
        except KeyError as exc:
            suggestions = get_close_matches(operation, SDK_METHODS_BY_NAME)
            raise EdgarError(
                f"Unknown EDGAR SDK operation {operation!r}; "
                f"close names: {suggestions}. Use client.search(query) to discover operations."
            ) from exc
        method = getattr(self, spec.sdk_method)
        return {
            "operation": spec.tool_name, "sdk_method": spec.sdk_method,
            "description": method.__doc__ or "", "signature": str(inspect.signature(method)),
            "api_method": spec.api_method, "api_path": spec.api_path,
            "contract_version": spec.contract_version,
        }

    def _invoke(
        self, operation: str, arguments: Mapping[str, object], *,
        timeout: float | None = None,
    ) -> Any:
        self._ensure_open()
        spec = SDK_METHODS_BY_NAME[operation]
        args = self._clean_params(arguments)
        if operation == "get_filing_sections":
            args["max_words"] = arguments["max_words"]
        if self._transport is not None:
            for name in spec.bridge_list_params:
                if isinstance(args.get(name), str):
                    args[name] = [args[name]]
            return self._transport.call(spec.tool_name, args)

        path = spec.api_path
        for name in spec.path_params:
            path = path.replace("{" + name + "}", quote(str(args.pop(name)), safe=""))
        if operation in {"get_filing_facts", "get_filing_fact_inventory"}:
            args["filing"] = {"accession": args.pop("accession")}
        if spec.api_method == "POST":
            return self._request(spec.api_method, path, json=args, timeout=timeout)
        if operation == "get_filing_sections":
            if args["max_words"] is None:
                args["max_words"] = "none"
            if isinstance(args.get("sections"), list):
                args["sections"] = ",".join(args["sections"])
        if operation in {"search_extractions", "get_extraction_series"}:
            classes = args.pop("class_", None)
            if classes is not None:
                args["class"] = classes if isinstance(classes, str) else ",".join(classes)
            attributes = args.pop("attributes", None)
            if attributes is not None:
                args.update({f"attr.{key}": value for key, value in attributes.items()})
        return self._request(spec.api_method, path, params=args, timeout=timeout)

    def _attribute_values(
        self, attributes: Mapping[str, str | Sequence[str]] | None,
    ) -> dict[str, str | list[str]] | None:
        if attributes is None:
            return None
        return {key: cast(str | list[str], self._role_values(value))
                for key, value in attributes.items()}

    def _ensure_open(self) -> None:
        if self._closed:
            raise EdgarError("client is closed")

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: Mapping[str, Any] | None = None,
        timeout: float | None = None,
    ) -> Any:
        self._ensure_open()
        if timeout is not None and timeout <= 0:
            raise ValueError("timeout must be positive")

        normalized_method = method.upper()
        url = self._url(path)
        request_metadata = self._request_metadata(
            normalized_method,
            url,
            params=params,
            json=json,
        )

        try:
            response = cast(requests.Session, self._session).request(
                normalized_method,
                url,
                headers=self.headers(),
                params=dict(params or {}),
                json=dict(json or {}) if json is not None else None,
                timeout=timeout or self.timeout,
            )
        except requests.Timeout as exc:
            raise EdgarTimeoutError(request=request_metadata) from exc
        except requests.RequestException as exc:
            message = self._redact_text(str(exc) or "Request failed")
            raise EdgarTransportError(message, request=request_metadata) from exc

        response_metadata = self._response_metadata(response)
        if response.status_code >= 400:
            raise self._api_error_from_response(
                response,
                request=request_metadata,
                response_metadata=response_metadata,
            )

        try:
            return response.json()
        except ValueError as exc:
            raise EdgarAPIError(
                response.status_code,
                "Response was not valid JSON",
                error_type="invalid_json",
                details=self._text_details(response.text),
                request_id=response.headers.get("X-Request-ID"),
                request=request_metadata,
                response=response_metadata,
            ) from exc

    def close(self) -> None:
        if self._closed:
            return
        if self._owns_session:
            cast(requests.Session, self._session).close()
        self._closed = True

    def __enter__(self) -> EdgarClient:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        del exc_type, exc, traceback
        self.close()

    def __repr__(self) -> str:
        key_state = "set" if self.api_key else "unset"
        return (
            f"{self.__class__.__name__}("
            f"base_url={self.base_url!r}, "
            f"timeout={self.timeout!r}, "
            f"api_key=<{key_state}>"
            ")"
        )

    def _url(self, path: str) -> str:
        if not path or not path.strip():
            raise ValueError("path must be a non-empty API path")
        return f"{self.base_url}/{path.lstrip('/')}"

    def _clean_params(self, params: Mapping[str, Any]) -> dict[str, Any]:
        return {key: value for key, value in params.items() if value is not None}

    def _warm_items(
        self,
        items: Sequence[Mapping[str, Any]] | None,
        *,
        ticker: str | None,
        year: int | None,
        quarter: int | None,
        full_year_mode: bool,
    ) -> list[dict[str, Any]]:
        if items is not None:
            if not items:
                raise ValueError("items must contain at least one warm request")
            return [dict(item) for item in items]
        if ticker is None or year is None or quarter is None:
            raise ValueError("provide items or ticker, year, and quarter")
        return [
            {
                "ticker": ticker,
                "year": year,
                "quarter": quarter,
                "full_year_mode": full_year_mode,
            }
        ]

    def _role_values(self, role: str | Sequence[str] | None) -> str | list[str] | None:
        if role is None:
            return None
        if isinstance(role, str):
            return role
        return list(role)

    def _request_metadata(
        self,
        method: str,
        url: str,
        *,
        params: Mapping[str, Any] | None,
        json: Mapping[str, Any] | None,
    ) -> dict[str, Any]:
        return {
            "method": method,
            "url": url,
            "headers": self._redact_mapping(self.headers()),
            "params": self._redact_mapping(params or {}),
            "json": self._redact_mapping(json or {}),
        }

    def _response_metadata(self, response: requests.Response) -> dict[str, Any]:
        response_url = getattr(response, "url", None)
        return {
            "status_code": response.status_code,
            "url": (
                self._redact_text(response_url)
                if isinstance(response_url, str)
                else response_url
            ),
            "headers": self._redact_mapping(dict(response.headers)),
        }

    def _api_error_from_response(
        self,
        response: requests.Response,
        *,
        request: Mapping[str, Any],
        response_metadata: Mapping[str, Any],
    ) -> EdgarAPIError:
        payload = self._response_json(response)
        message = f"HTTP {response.status_code}"
        error_cls, error_type = self._error_classification(response.status_code)
        details: Any | None = None

        if isinstance(payload, Mapping):
            message = self._redact_text(
                str(payload.get("message") or payload.get("error") or message)
            )
            error_type = (
                str(payload["error_type"])
                if payload.get("error_type") is not None
                else error_type
            )
            details = self._redact_value(self._details_from_payload(payload))
        else:
            error_type = "non_json_error"
            text = self._redact_text(response.text.strip())
            if text:
                message = text[:300]
                details = self._text_details(text)

        return error_cls(
            response.status_code,
            message,
            error_type=error_type,
            details=details,
            request_id=response.headers.get("X-Request-ID"),
            request=request,
            response=response_metadata,
        )

    def _response_json(self, response: requests.Response) -> Any:
        try:
            return response.json()
        except ValueError:
            return None

    def _details_from_payload(self, payload: Mapping[str, Any]) -> Any | None:
        details = payload.get("details")
        if details is None and "detail" in payload:
            details = {"detail": payload["detail"]}
        if "cta" not in payload:
            return details
        if details is None:
            return {"cta": payload["cta"]}
        if isinstance(details, dict):
            return {**details, "cta": payload["cta"]}
        return {"details": details, "cta": payload["cta"]}

    def _error_classification(
        self, status_code: int
    ) -> tuple[type[EdgarAPIError], str | None]:
        if status_code in {401, 403}:
            return EdgarAuthError, "auth_error"
        if status_code == 429:
            return EdgarRateLimitError, "rate_limit"
        if status_code == 404:
            return EdgarNotFoundError, "not_found"
        if status_code in {400, 422}:
            return EdgarValidationError, "validation_error"
        return EdgarAPIError, None

    def _text_details(self, text: str) -> dict[str, str] | None:
        if not text:
            return None
        return {"text": self._redact_text(text)[:500]}

    def _redact_mapping(self, value: Mapping[str, Any]) -> dict[str, Any]:
        redacted: dict[str, Any] = {}
        for key, item in value.items():
            if self._is_secret_key(key):
                redacted[str(key)] = _REDACTED
            else:
                redacted[str(key)] = self._redact_value(item)
        return redacted

    def _redact_value(self, value: Any) -> Any:
        if isinstance(value, Mapping):
            return self._redact_mapping(value)
        if isinstance(value, list):
            return [self._redact_value(item) for item in value]
        if isinstance(value, str):
            return self._redact_text(value)
        return value

    def _is_secret_key(self, key: object) -> bool:
        normalized = str(key).lower().replace("-", "_")
        return (
            normalized == "key"
            or normalized.endswith("_key")
            or any(marker in normalized for marker in _SECRET_FIELD_MARKERS)
        )

    def _redact_text(self, text: str) -> str:
        if self.api_key and len(self.api_key) >= 4:
            return text.replace(self.api_key, _REDACTED)
        return text
