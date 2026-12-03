"""Guard the requests-only SDK's wire types against the optional contract package."""

from __future__ import annotations

import os
import subprocess
import sys
from enum import Enum
from pathlib import Path
from typing import Any, Literal, get_args, get_origin, get_type_hints

import pytest

# Parity is against the contract package of THIS checkout: a detached gate tree would
# otherwise import the canonical tree's editable install and compare against the wrong
# revision. The in-repo src is preferred when present; the test still skips without it.
_IN_REPO_CONTRACTS_SRC = Path(__file__).resolve().parents[2] / "edgar_transport_contracts" / "src"
if _IN_REPO_CONTRACTS_SRC.is_dir() and str(_IN_REPO_CONTRACTS_SRC) not in sys.path:
    sys.path.insert(0, str(_IN_REPO_CONTRACTS_SRC))
    for _name in [name for name in sys.modules if name.split(".")[0] == "edgar_transport_contracts"]:
        del sys.modules[_name]
contracts = pytest.importorskip("edgar_transport_contracts")

from edgarparser import models


def _sdk_literal_values(model_name: str, field_name: str) -> set[Any]:
    annotation = get_type_hints(getattr(models, model_name))[field_name]
    assert get_origin(annotation) is Literal, f"{model_name}.{field_name} must be a Literal"
    return set(get_args(annotation))


def _contract_values(model_name: str, field_name: str) -> set[Any]:
    annotation = getattr(contracts, model_name).model_fields[field_name].annotation
    if isinstance(annotation, type) and issubclass(annotation, Enum):
        return {member.value for member in annotation}
    assert get_origin(annotation) is Literal, f"{model_name}.{field_name} is not closed"
    return set(get_args(annotation))


@pytest.mark.parametrize(
    ("model_name", "field_name"),
    [
        ("KpiLaneGap", "reason"),
        ("OmittedTable", "stage"),
        ("MeasureType", "unit"),
        ("MeasureType", "observation_basis"),
        ("ScaledQuantity", "presentation_scale"),
        ("ScaledQuantity", "scale_provenance"),
        ("TypedPeriod", "period_type"),
        ("TypedPeriod", "temporal_kind"),
        ("SeriesContinuityLinkV1", "contract_version"),
        ("SeriesContinuityLinkV1", "surface"),
        ("SeriesContinuityLinkV1", "status"),
    ],
)
def test_sdk_kpi_literal_vocabularies_match_contracts(
    model_name: str, field_name: str,
) -> None:
    assert _sdk_literal_values(model_name, field_name) == _contract_values(
        model_name, field_name,
    )


def test_sdk_omitted_table_reasons_include_exactly_ratified_and_legacy_reasons() -> None:
    # The SDK reads stored artifacts as well as today's strict writer payloads.
    expected = _contract_values("OmittedTable", "reason") | set(
        contracts.LEGACY_OMITTED_TABLE_REASONS,
    )
    assert _sdk_literal_values("OmittedTable", "reason") == expected


@pytest.mark.parametrize(
    ("model_name", "field_name"),
    [
        ("IssuerNonGaapBridgeV3", "contract_version"),
        ("IssuerNonGaapBridgeV3", "canonical_output_metric"),
        ("IssuerNonGaapBridgeV3", "metric_family"),
        ("IssuerNonGaapBridgeV3", "value_scale"),
        ("IssuerNonGaapBridgeV3", "granularity"),
        ("NonGaapBridgeComponent", "role"),
        ("NonGaapBridgeComponent", "sign"),
        ("BridgeClosureState", "state"),
        ("NonGaapBridgeDiagnostic", "reason"),
        ("IssuerNonGaapBridgeResponseV3", "contract_version"),
        ("IssuerNonGaapBridgeResponseV4", "contract_version"),
        ("IssuerNonGaapBridgeResponseV4", "status"),
        ("NonGaapSpanOutcome", "outcome"),
        ("NonGaapAcceptedAtEvidence", "content_encoding"),
        ("NonGaapDocumentSource", "producer_id"),
        ("NonGaapDocumentSource", "document_content_type"),
        ("NonGaapDocumentSource", "content_encoding"),
        ("NonGaapDocumentSource", "amendment_status"),
        ("NonGaapTextEvidence", "content_norm"),
        ("EvidencedBlank", "kind"),
        ("EvidencedBlank", "reason"),
    ],
)
def test_sdk_bridge_literal_vocabularies_match_contracts(
    model_name: str, field_name: str,
) -> None:
    assert _sdk_literal_values(model_name, field_name) == _contract_values(
        model_name, field_name,
    )


@pytest.mark.parametrize(
    ("alias_name", "model_name", "field_name"),
    [
        ("NonGaapAdjustmentRole", "NonGaapBridgeComponent", "role"),
        ("BridgeFailureReason", "NonGaapBridgeDiagnostic", "reason"),
        ("NonGaapReconciliationStatus", "IssuerNonGaapBridgeResponseV4", "status"),
        ("NonGaapSpanOutcomeKind", "NonGaapSpanOutcome", "outcome"),
    ],
)
def test_sdk_bridge_exported_aliases_match_contracts(
    alias_name: str, model_name: str, field_name: str,
) -> None:
    annotation = getattr(models, alias_name)
    assert get_origin(annotation) is Literal, f"{alias_name} must be a Literal"
    assert set(get_args(annotation)) == _contract_values(model_name, field_name)


@pytest.mark.parametrize(
    "model_name",
    [
        "NonGaapAcceptedAtEvidence",
        "NonGaapDocumentSource",
        "NonGaapTextEvidence",
        "CellRef",
        "EvidencedBlank",
        "BridgeOperand",
        "NonGaapBridgeComponent",
        "BridgeClosureState",
        "NonGaapBridgeDiagnostic",
        "IssuerNonGaapBridgeV3",
        "IssuerNonGaapBridgeResponseV3",
        "SpanRef",
        "NonGaapSpanOutcome",
        "IssuerNonGaapBridgeResponseV4",
    ],
)
def test_sdk_bridge_wire_keys_match_contracts(model_name: str) -> None:
    sdk_fields = get_type_hints(getattr(models, model_name))
    # model_fields intentionally excludes properties such as effective_metric_key
    # and arithmetic_closed: those are producer conveniences, not wire fields.
    contract_fields = getattr(contracts, model_name).model_fields
    assert set(sdk_fields) == set(contract_fields)


def test_sdk_xbrl_fact_reference_matches_contract_shape() -> None:
    assert set(get_type_hints(models.XbrlFactRef)) == set(
        contracts.XbrlFactRef.model_fields,
    )
    assert set(get_type_hints(models.TypedKpiObservation)) == set(
        contracts.TypedKpiObservation.model_fields,
    )
    assert get_type_hints(models.TypedKpiObservation)["xbrl_fact_ref"] == (
        models.XbrlFactRef | None
    )
    assert contracts.TypedKpiObservation.model_fields["xbrl_fact_ref"].annotation == (
        contracts.XbrlFactRef | None
    )


@pytest.mark.parametrize(
    "model_name", ["KpiExplanation", "TableContext", "TypedKpiObservation", "KpiDriverRowsV2"],
)
def test_sdk_kpi_explanation_types_match_contract_field_sets(model_name: str) -> None:
    assert set(get_type_hints(getattr(models, model_name))) == set(
        getattr(contracts, model_name).model_fields,
    )


_KPI_RESULT_MODELS = (
    "KpiDriverRowsV2",
    "SeriesContinuityLinkV1",
    "TypedKpiObservation",
    "KpiExplanation",
    "TableContext",
    "OmittedTable",
    "KpiLaneGap",
    "ReaderRecord",
    "CanonicalSeriesMatch",
    "KpiDate",
    "KpiGap",
    "KpiLocator",
    "ScaledQuantity",
    "MeasureType",
    "TypedPeriod",
    "XbrlFactRef",
)


@pytest.mark.parametrize("model_name", _KPI_RESULT_MODELS)
def test_sdk_kpi_result_models_match_contract_fields(model_name: str) -> None:
    """Pin every KPI result model field-for-field so a v1 wheel cannot share this version."""
    assert set(get_type_hints(getattr(models, model_name))) == set(
        getattr(contracts, model_name).model_fields,
    )


def test_sdk_kpi_driver_rows_contract_version_is_v2() -> None:
    assert _sdk_literal_values("KpiDriverRowsV2", "contract_version") == _contract_values(
        "KpiDriverRowsV2", "contract_version",
    )
    assert _sdk_literal_values("KpiDriverRowsV2", "contract_version") == {
        "edgar-operational-kpi-driver-rows.v2",
    }


def test_sdk_models_import_without_contracts_or_pydantic() -> None:
    source_root = Path(__file__).resolve().parents[1] / "src"
    script = """
import builtins
import sys

original_import = builtins.__import__
def sdk_only(name, *args, **kwargs):
    if name.split(".")[0] in {"edgar_transport_contracts", "pydantic"}:
        raise AssertionError("SDK imported optional contract dependency: " + name)
    return original_import(name, *args, **kwargs)

builtins.__import__ = sdk_only
import edgarparser.models
assert not any(
    name.split(".")[0] in {"edgar_transport_contracts", "pydantic"}
    for name in sys.modules
)
"""
    env = dict(os.environ)
    env["PYTHONPATH"] = str(source_root)
    subprocess.run(
        [sys.executable, "-c", script],
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )


def test_parity_module_skips_when_contract_package_is_absent() -> None:
    script = """
import builtins
import runpy
import sys
import pytest

original_import = builtins.__import__
def without_contracts(name, *args, **kwargs):
    if name.split(".")[0] == "edgar_transport_contracts":
        raise ModuleNotFoundError("contracts intentionally absent", name=name)
    return original_import(name, *args, **kwargs)

builtins.__import__ = without_contracts
try:
    runpy.run_path(sys.argv[1])
except pytest.skip.Exception:
    pass
else:
    raise AssertionError("parity module did not skip without the optional package")
"""
    subprocess.run(
        [sys.executable, "-c", script, str(Path(__file__).resolve())],
        check=True,
        capture_output=True,
        text=True,
    )
