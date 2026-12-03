"""Stable decoded EDGAR result fields, without runtime projection or coercion.

These TypedDicts document fields on the producer's response variants. Optional
keys accommodate partial/cold responses; complete dictionaries, extra fields,
and nested citation/provenance objects are always returned unchanged.

Transport vocabulary mirrors are checked against edgar_transport_contracts by
the optional contract-parity tests; importing this SDK requires neither that
package nor Pydantic. Dates and decimals retain their decoded JSON string form.
"""

from typing import Literal, TypedDict


class ResultEnvelope(TypedDict, total=False):
    status: str
    semantic_status: str | None
    coverage_status: str | None
    coverage_warning: str | None


class FilingIdentity(TypedDict, total=False):
    accession: str | None
    cik: str | None
    form: str | None
    form_type: str | None
    filing_date: str | None
    period_end: str | None
    report_date: str | None
    fiscal_year: int | None
    fiscal_quarter: int | None
    primary_document: str | None
    url: str | None
    filing_url: str | None
    document_url: str | None
    primary_document_url: str | None
    restated_accession: str | None
    restating_accessions: list[str]
    lineage_degeneracies: list[str]


class MetricMatch(TypedDict, total=False):
    metric: str | None
    current_value: float | int | None
    prior_value: float | int | None
    yoy_change: float | int | None
    yoy_change_pct: str | None
    date_type: str | None
    axis_key: str | None
    dimensions: list[dict[str, object]] | None
    source: str | None
    source_ref: dict[str, object] | None
    scale: str | None
    equivalence_group_id: str | None
    presentation_roles: list[str]
    statement_roles: list[str]


class FinancialsResult(ResultEnvelope, total=False):
    facts: list[dict[str, object]]


class MetricResult(ResultEnvelope, total=False):
    matches: list[MetricMatch]


class MetricSeriesEntry(TypedDict, total=False):
    contract_version: str
    period: str
    period_ref: dict[str, object]
    year: int
    quarter: int
    value: float | int | None
    quantity: dict[str, object] | None
    calculation_ready: bool
    semantic_error: str | None
    prior_value: float | int | None
    status: str
    source_identity: dict[str, object] | None


class MetricSeriesResult(ResultEnvelope, total=False):
    contract_version: Literal["edgar-metric-series.v1"]
    ticker: str
    metric_name: str
    full_year_mode: bool
    periods_requested: int
    periods_returned: int
    periods_cached: int
    periods_fetched: int
    periods_failed: int
    periods_missing: int
    periods_uncached: int | None
    series: list[MetricSeriesEntry]


class ListMetricsResult(ResultEnvelope, total=False):
    ticker: str
    year: int
    quarter: int
    full_year_mode: bool
    source: dict[str, object]
    total_candidates: int
    returned_candidates: int
    metrics: list[dict[str, object]]
    hint: str


class SearchMetricsResult(ResultEnvelope, total=False):
    ticker: str
    year: int
    quarter: int
    query: str
    source: dict[str, object]
    total_matches: int
    matches: list[dict[str, object]]
    low_confidence: bool
    hint: str


class StatementResult(ResultEnvelope, total=False):
    ticker: str
    statement: str
    template_used: str
    template_version: int
    concept_registry_version: int
    concept_definition_version: int
    rows: list[dict[str, object]]
    unmapped_tags_count: int
    unmapped_concepts: list[str]


class FilingsResult(ResultEnvelope, total=False):
    ticker: str | None
    year: int | None
    quarter: int | None
    source: str | None
    resolved_cik: str | None
    forms: list[str]
    fiscal_years: list[int]
    as_of: str
    filed_after: str | None
    missing_fiscal_years: list[int]
    filings: list[FilingIdentity]


class EventFilingsResult(ResultEnvelope, total=False):
    ticker: str | None
    resolved_cik: str
    filing_date_from: str | None
    filing_date_to: str | None
    form_types: list[str]
    filings: list[dict[str, object]]
    total_matches: int
    text_search: dict[str, object]


class FilingDocumentResult(ResultEnvelope, total=False):
    filing: FilingIdentity
    markdown: str


class FilingTextSearchResult(ResultEnvelope, total=False):
    query: dict[str, object]
    filing: dict[str, object]
    form_type: str | None
    searched_sections: list[str]
    hits_count: int
    cache_status: Literal["warm", "partial", "cold"]
    markdown_chars_searched: int
    hits: list[dict[str, object]]
    citation_state: str


class FilingFactsResult(TypedDict, total=False):
    contract_version: Literal["filing_facts.v1"]
    producer: dict[str, object]
    filing: dict[str, object]
    retrieval: dict[str, object]
    results: list[dict[str, object]]


class FilingFactInventoryResult(TypedDict, total=False):
    contract_version: Literal["filing_fact_inventory.v1"]
    producer: dict[str, object]
    filing: dict[str, object]
    retrieval: dict[str, object]
    structurally_complete: bool
    reported_facts_complete: bool
    total_qnames: int
    total_matching: int
    offset: int
    limit: int
    next_offset: int | None
    entries: list[dict[str, object]]


class ConceptResult(ResultEnvelope, total=False):
    available: bool
    concept_name: str
    concept_registry_version: int
    concept_definition_version: int
    concept: dict[str, object]
    equivalents_considered: list[str]
    dimensions_considered: list[str] | None
    value: float | int | None
    prior_value: float | int | None
    yoy_change: float | int | None
    yoy_change_pct: str | None
    source_ref: dict[str, object] | None
    scale: str | None
    matches: list[MetricMatch]


class CompareConceptResult(ResultEnvelope, total=False):
    concept_name: str
    concept: dict[str, object]
    rows: list[dict[str, object]]
    period_mismatch: bool
    latest_period_per_ticker: dict[str, str | None]
    tickers_unresolved: list[str]


class ConceptTrendResult(ResultEnvelope, total=False):
    ticker: str
    concept_name: str
    concept: dict[str, object]
    period_from: str
    period_to: str
    series: list[dict[str, object]]
    periods_uncached: list[str]


class ConceptCitationResult(ResultEnvelope, total=False):
    ticker: str
    year: int
    quarter: int
    concept_name: str
    concept: dict[str, object]
    value_resolution: dict[str, object]
    narrative_status: Literal["ok", "partial", "empty", "not_attempted"]
    narrative_sources_searched: list[str]
    evidence_layers_consulted: list[str]
    extraction_schemas_used: list[str]
    citations: list[dict[str, object]]


class DescribeFilingResult(ResultEnvelope, total=False):
    ticker: str
    year: int
    quarter: int


class FilingSection(TypedDict, total=False):
    header: str | None
    state: Literal["body", "cross_reference", "absent", "missing"] | None
    text: str | None
    tables: list[str] | None
    word_count: int | None
    cross_reference_target: str | None
    declaration_type: str | None


class FilingSectionsResult(ResultEnvelope, total=False):
    filing_type: str | None
    filing: FilingIdentity | None
    result_status: str | None
    sections: dict[str, FilingSection] | None
    sections_found: list[str] | None
    sections_missing: list[str] | None
    sections_by_state: dict[str, list[str]] | None


class FilingCoverFactsResult(ResultEnvelope, total=False):
    facts: list[dict[str, object]]


class FilingTable(TypedDict, total=False):
    table_id: str
    table_position: int | None
    section: str
    description: str | None
    unit_hint: str | None
    table_type: str | None
    total_data_rows: int | None
    header_rows: list[list[str]]
    data_rows: list[list[str]]
    first_labels: list[str] | None


class FilingTablesResult(ResultEnvelope, total=False):
    ticker: str
    filing_type: str
    filing: FilingIdentity | None
    table_count: int
    tables: list[FilingTable]
    filing_identity_verified: bool


class SearchFilingTablesResult(ResultEnvelope, total=False):
    query: dict[str, object]
    matches_count: int
    matches: list[dict[str, object]]


class CompareFilingTablesResult(ResultEnvelope, total=False):
    query: dict[str, object]
    rows: list[dict[str, object]]
    tickers_requested_count: int
    tickers_returned_count: int


class SearchExtractionsResult(ResultEnvelope, total=False):
    query: dict[str, object]
    searched_periods: list[dict[str, int]]
    candidate_filings_count: int
    filings_with_cache_count: int
    filings_missing_cache_count: int
    filings_missing_cache: list[dict[str, object]]
    hits_count: int
    hits: list[dict[str, object]]


class ExtractionSeriesResult(ResultEnvelope, total=False):
    query: dict[str, object]
    searched_periods: list[dict[str, int]]
    series: list[dict[str, object]]
    total_hits_count: int


class ExtractionSchemasResult(ResultEnvelope, total=False):
    schemas: list[dict[str, object]]


MeasureUnit = Literal[
    "dollars", "count", "share_count", "percentage", "ratio", "multiple",
    "days", "per_count", "per_share",
]
Scale = Literal["units", "thousands", "millions", "billions"]
ScaleProvenance = Literal[
    "row_label", "column_header", "table_caption", "monetary_preamble",
    "xbrl", "declared", "value_text", "sec_form_instruction", "none",
]


class MeasureType(TypedDict, total=False):
    unit: MeasureUnit
    observation_basis: Literal["period_flow", "period_end", "period_average"]
    currency: str | None
    counted_entity: str | None


class ScaledQuantity(TypedDict, total=False):
    kind: Literal["quantity"]
    measure: MeasureType
    canonical_value: str
    presentation_scale: Scale
    scale_provenance: ScaleProvenance
    scale_evidence: str | None


class EvidencedBlank(TypedDict, total=False):
    kind: Literal["evidenced_blank"]
    reason: Literal["dash"]


class TypedPeriod(TypedDict, total=False):
    fiscal_year: int
    period_type: Literal["annual", "quarterly", "ytd", "ttm"]
    temporal_kind: Literal["instant", "duration"]
    period_end: str
    period_start: str | None
    quarter: int | None
    inferred: bool


class CanonicalSeriesMatch(TypedDict, total=False):
    issuer_series_key: str
    canonical_role: str | None
    match_basis: Literal["approved_binding", "issuer_specific"]
    binding_ref: str | None


class KpiDate(TypedDict, total=False):
    kind: Literal["date"]
    value: str


class KpiGap(TypedDict, total=False):
    kind: Literal["gap"]
    reason: str
    detail: str


class KpiLocator(TypedDict, total=False):
    accession: str
    section: str
    table_id: str | None
    row: int | None
    column: int | None
    span: str


class XbrlFactRef(TypedDict, total=False):
    concept: str
    axis_key: str | None
    period_start: str | None
    period_end: str
    fact_id: str


class KpiExplanation(TypedDict, total=False):
    """Verbatim parser text attached to a KPI (absent from the wire while empty)."""

    kind: Literal[
        "footnote", "caption", "lead_in", "section_preamble", "table_note", "row_note", "prose_context", "definition",
    ]
    text: str
    span_id: str | None
    cell: list[int] | None
    marks: list[str]
    grounded: bool


class TableContext(TypedDict, total=False):
    """One table's own text, once per ``(accession, table_id)``."""

    accession: str
    table_id: str
    caption: str | None
    lead_in: list[str]
    section_preamble: str | None
    footnotes: list[KpiExplanation]
    table_note: KpiExplanation | None


class TypedKpiObservation(TypedDict, total=False):
    observation_id: str
    metric_name: str
    series: CanonicalSeriesMatch
    period: TypedPeriod | None
    value: ScaledQuantity | KpiDate | KpiGap
    value_raw: str
    locator: KpiLocator
    evidence_id: str | None
    additional_locators: list[KpiLocator]
    dimensions: dict[str, str]
    value_semantic: Literal["level", "growth_rate", "change_amount"]
    grounded: bool
    calculation_ready: bool
    lane: Literal["table", "prose"]
    notes: list[str]
    xbrl_fact_ref: XbrlFactRef | None
    explanations: list[KpiExplanation]


class OmittedTable(TypedDict, total=False):
    """Tolerant reader: ratified writer reasons plus legacy stored-artifact reasons."""

    table_id: str
    section: str | None
    stage: Literal["parser", "interpreter", "reader", "canonicalizer", "binder"]
    reason: Literal[
        "outside_section", "layout_or_junk", "empty_after_headers",
        "structural_suppression", "class_suppression", "no_positive_signal",
        "statement_overlap", "missing_headers", "xbrl_match_required",
        "classifier_unavailable", "unresolved_measure", "unresolved_period",
        "junk", "xbrl_redundant", "binder_unavailable", "binding_invalid", "not_operating",
    ]
    detail: str


class KpiLaneGap(TypedDict, total=False):
    lane: Literal["table", "prose"]
    reason: Literal[
        "value_unparseable", "period_unresolved", "unit_unresolved", "ambiguous",
        "reader_unavailable", "not_disclosed", "financials_unavailable", "gaap_face_line", "numeric_span_without_figure",
    ]
    detail: str


class ReaderRecord(TypedDict, total=False):
    lane: Literal["table", "prose"]
    reader_version: str
    provider_name: str | None
    model_name: str | None


ContinuityStatus = Literal[
    "exact_tieout",
    "rounding_tieout",
    "structural_match",
    "basis_break",
]
ContinuitySurface = Literal[
    "operational_kpi",
    "filing_facts",
    "hybrid_table",
    "non_gaap_bridge",
]
ContinuityLane = Literal["table", "prose", "xbrl"]


class SeriesContinuityLinkV1(TypedDict, total=False):
    contract_version: Literal["series-continuity-link.v1"]
    link_id: str
    surface: ContinuitySurface
    prior_accession: str
    current_accession: str
    shared_period: TypedPeriod
    prior_key: str
    current_key: str
    status: ContinuityStatus
    prior_label: str | None
    current_label: str | None
    prior_qname: str | None
    current_qname: str | None
    prior_lane: ContinuityLane | None
    current_lane: ContinuityLane | None
    prior_observation_id: str | None
    current_observation_id: str | None
    prior_value: ScaledQuantity | EvidencedBlank | None
    current_value: ScaledQuantity | EvidencedBlank | None
    residual: str | None
    detail: str | None


class KpiDriverRowsV2(TypedDict, total=False):
    contract_version: Literal["edgar-operational-kpi-driver-rows.v2"]
    rows: list[TypedKpiObservation]
    omitted_tables: list[OmittedTable]
    lane_gaps: list[KpiLaneGap]
    readers: list[ReaderRecord]
    table_context: list[TableContext]
    definitions: list[KpiExplanation]
    continuity_links: list[SeriesContinuityLinkV1]
    cross_lane_links: list[SeriesContinuityLinkV1]


NonGaapOutputMetricId = Literal[
    "adjusted_ebitda", "adjusted_ebitda_margin",
    "non_gaap_operating_income", "non_gaap_operating_margin",
    "non_gaap_net_income",
    "non_gaap_net_income_attributable_to_common_stockholders",
    "non_gaap_net_income_per_share_basic", "non_gaap_net_income_per_share_diluted",
    "non_gaap_basic_shares", "non_gaap_diluted_shares",
    "non_gaap_gross_profit", "non_gaap_gross_margin",
    "non_gaap_free_cash_flow", "consolidated_operating_profit",
    "non_gaap_cost_of_revenue", "non_gaap_cost_of_sales",
    "non_gaap_operating_expenses", "non_gaap_research_and_development_expense",
    "non_gaap_sales_and_marketing_expense", "non_gaap_general_and_administrative_expense",
    "non_gaap_provision_for_income_taxes", "non_gaap_operating_cash_flow",
    "other",
]
NonGaapAdjustmentRole = Literal[
    "stock_based_compensation", "acquired_intangible_amortization", "acquisition_related",
    "restructuring", "impairment", "litigation", "depreciation_and_amortization",
    "interest_expense", "interest_income", "income_tax_effect", "pre_tax_adjustments_total",
    "investment_gain_loss", "fx", "capex", "capitalized_software", "other",
]
NonGaapMetricFamily = Literal[
    "income", "per_share", "share_count", "margin_pct", "expense", "cash_flow", "other",
]
BridgeGranularity = Literal["itemized", "condensed_summary"]
BridgeClosureKind = Literal["exact", "rounding_consistent", "unexplained"]
BridgeFailureReason = Literal[
    "no_bridge_table", "binding_invalid", "arithmetic_open", "rounding_consistent",
    "footnote_unpublished",
    "output_metric_uncanonical", "duplicate_bridge_omitted",
]
NonGaapReconciliationStatus = Literal[
    "success", "reconciliation_unread", "no_reconciliation_table",
]
NonGaapSpanOutcomeKind = Literal["bridge", "period_not_presented", "unread"]
SpanUnreadReason = Literal[
    "period_unresolved", "scale_unresolved", "cells_unreadable", "binding_invalid",
]


class CellRef(TypedDict, total=False):
    table_index: int
    row_index: int
    column_index: int


class NonGaapAcceptedAtEvidence(TypedDict, total=False):
    artifact_kind: str
    artifact_locator: str
    content_encoding: Literal["identity", "gzip"]
    document_sha256: str
    document_byte_count: int
    decompressed_document_sha256: str
    decompressed_document_byte_count: int
    result_key: str
    raw_value: str
    canonical_accepted_at: str


class NonGaapDocumentSource(TypedDict, total=False):
    producer_id: Literal["edgar_updater"]
    ticker: str
    cik: str
    form: str
    accession: str
    accepted_at: str
    filing_date: str
    report_date: str | None
    filing_url: str
    document_url: str
    document_name: str
    artifact_kind: str
    artifact_locator: str
    document_content_type: Literal["html", "markdown"]
    content_encoding: Literal["identity", "gzip"]
    document_sha256: str
    document_byte_count: int
    decompressed_document_sha256: str
    decompressed_document_byte_count: int
    accepted_at_evidence: NonGaapAcceptedAtEvidence
    amendment_status: Literal["original", "amendment", "not_determined"]
    supersedes_accession: str | None
    superseded_by_accession: str | None


class NonGaapTextEvidence(TypedDict, total=False):
    text: str
    content_norm: Literal["visible-document-text.v1"]
    content_sha256: str
    char_start: int
    char_end: int
    result_key: str
    footnote_key: str | None


class BridgeOperand(TypedDict, total=False):
    issuer_label: str
    cell: CellRef
    value: ScaledQuantity | EvidencedBlank
    value_raw: str
    footnote_keys: list[str]


class NonGaapBridgeComponent(TypedDict, total=False):
    role: NonGaapAdjustmentRole
    issuer_label: str
    sign: Literal[1, -1]
    cell: CellRef
    value: ScaledQuantity | EvidencedBlank
    footnote_keys: list[str]
    role_ordinal: int | None


class BridgeClosureState(TypedDict, total=False):
    state: BridgeClosureKind
    residual: str
    half_ulp_budget: str
    decimal_places: list[int | None] | dict[str, int | None]
    subtotal_residuals: list[str]
    subtotal_half_ulp_budgets: list[str]


class IssuerNonGaapBridgeV3(TypedDict, total=False):
    """Flattened bridge; source identity is separate from output classification.

    ``bridge_id`` uses the canonical metric, or ``other:<output_metric_slug>``.
    Intermediate chain outputs are ``subtotals``, never ``chained_from`` links.
    """

    contract_version: Literal["issuer-non-gaap-bridge.v3"]
    canonical_output_metric: NonGaapOutputMetricId
    output_metric_slug: str
    output_metric_label: str
    gaap_metric_label: str
    metric_family: NonGaapMetricFamily
    currency_label: str
    value_scale: Scale
    source: NonGaapDocumentSource
    period: TypedPeriod
    definition: NonGaapTextEvidence | None
    footnotes: list[NonGaapTextEvidence]
    gaap_base: BridgeOperand
    components: list[NonGaapBridgeComponent]
    subtotals: list[BridgeOperand]
    disclosed_output: BridgeOperand
    recomputed_output: str
    output_residual: str
    subtotal_residuals: list[str]
    granularity: BridgeGranularity
    closure: BridgeClosureState
    bridge_id: str


class NonGaapBridgeDiagnostic(TypedDict, total=False):
    table_id: str
    reason: BridgeFailureReason
    detail: str
    residual: str | None
    footnote_mark: str | None
    effective_metric_key: str | None
    period: TypedPeriod | None
    label: str | None


class IssuerNonGaapBridgeResponseV3(TypedDict, total=False):
    contract_version: Literal["issuer-non-gaap-bridge-response.v3"]
    bridges: list[IssuerNonGaapBridgeV3]
    diagnostics: list[NonGaapBridgeDiagnostic]


class SpanRef(TypedDict, total=False):
    table_id: str
    gaap_row_index: int
    output_row_index: int


class NonGaapSpanOutcome(TypedDict, total=False):
    outcome: NonGaapSpanOutcomeKind
    span: SpanRef
    output_label: str
    canonical_metric_key: str | None
    identified_periods: list[str]
    unread_reason: SpanUnreadReason | None
    detail: str | None
    bridge_ids: list[str]


class IssuerNonGaapBridgeResponseV4(TypedDict, total=False):
    contract_version: Literal["issuer-non-gaap-bridge-response.v4"]
    reading_version: str
    status: NonGaapReconciliationStatus
    accession: str
    document_name: str
    document_sha256: str
    bridges: list[IssuerNonGaapBridgeV3]
    span_outcomes: list[NonGaapSpanOutcome]
    diagnostics: list[NonGaapBridgeDiagnostic]


class ReadStatementResult(TypedDict, total=False):
    """Decoded ``read_statement`` JSON, returned unchanged."""

    status: str
    contract_version: Literal["reported_statement.v1"]
    filing: dict[str, object]
    statements: list[dict[str, object]]
    statement: dict[str, object]
    columns: list[dict[str, object]]
    rows: list[dict[str, object]]
    page: dict[str, object]


class ReadLineItemResult(TypedDict, total=False):
    """Decoded ``read_line_item`` JSON, returned unchanged."""

    status: str
    contract_version: Literal["reported_line_item.v1"]
    filing: dict[str, object]
    columns: list[dict[str, object]]
    lines: list[dict[str, object]]
    page: int
    pages: int
    next_call: dict[str, object]


class FindLineItemsResult(TypedDict, total=False):
    """Decoded ``find_line_items`` JSON, returned unchanged."""

    status: str
    contract_version: Literal["reported_find_line_items.v1"]
    filing: dict[str, object]
    matches: list[dict[str, object]]
    next_call: dict[str, object]


class WarmMetricCacheResult(TypedDict, total=False):
    job_id: str
    status: Literal["accepted"]
    items_received: int
    items_enqueued: int
    items_skipped_cached: int
    poll_url: str


class WarmMetricCacheStatusResult(TypedDict, total=False):
    job_id: str
    status: Literal["accepted", "running", "done", "partial", "failed"]
    created_at: str
    updated_at: str
    counts: dict[str, int]
    items: list[dict[str, object]]
