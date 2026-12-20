"""Unit tests for scripts/check_closed_contracts_execution.py using synthetic HTTP fixtures."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

SCRIPT_PATH = (
    Path(__file__).resolve().parents[2]
    / "scripts"
    / "check_closed_contracts_execution.py"
)


def _load_script_module():
    spec = importlib.util.spec_from_file_location(
        "check_closed_contracts_execution", SCRIPT_PATH
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _FakeResponse:
    def __init__(self, payload: Any) -> None:
        self._payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> Any:
        return self._payload


class _FakeSession:
    """Synthetic HTTP client recording requests and returning fixture payloads."""

    def __init__(self, contracts: list[dict[str, Any]], execution_by_id: dict[str, list[dict[str, Any]]]) -> None:
        self.contracts = contracts
        self.execution_by_id = execution_by_id
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def get(self, url: str, params: dict[str, Any], timeout: int) -> _FakeResponse:
        self.calls.append((url, dict(params)))
        if "jbjy-vk9h" in url:
            return _FakeResponse(self.contracts)
        if "mfmm-jqmq" in url:
            cid = str(params.get("identificadorcontrato", ""))
            return _FakeResponse(self.execution_by_id.get(cid, []))
        raise AssertionError(f"Unexpected URL: {url}")


def test_run_linkage_check_prints_matches_and_no_execution_message(capsys) -> None:
    mod = _load_script_module()

    # Synthetic fixture data (not empirical procurement records)
    synthetic_contracts = [
        {
            "id_contrato": "CO1.PCCNTR.SYNTH001",
            "tipo_de_contrato": "Compraventa",
            "estado_contrato": "Cerrado",
        },
        {
            "id_contrato": "CO1.PCCNTR.SYNTH002",
            "tipo_de_contrato": "Suministros",
            "estado_contrato": "Cerrado",
        },
    ]
    synthetic_execution = {
        "CO1.PCCNTR.SYNTH001": [
            {
                "identificadorcontrato": "CO1.PCCNTR.SYNTH001",
                "tipoejecucion": "Recepción de artículos",
                "descripci_n": "Equipo de prueba sintético",
                "cantidadrecibida": "10",
            },
            {
                # Mismatched ID should be filtered out defensively
                "identificadorcontrato": "CO1.PCCNTR.OTHER999",
                "tipoejecucion": "Porcentaje",
            },
        ],
        "CO1.PCCNTR.SYNTH002": [],
    }
    session = _FakeSession(synthetic_contracts, synthetic_execution)

    results = mod.run_linkage_check(limit=5, session=session)
    captured = capsys.readouterr().out

    assert len(results) == 2
    assert len(results[0]["matches"]) == 1
    assert results[1]["matches"] == []

    # Verify Contracts API query parameters
    contracts_url, contracts_params = session.calls[0]
    assert contracts_url == mod.CONTRACTS_API_URL
    assert "estado_contrato = 'Cerrado'" in contracts_params["$where"]
    assert contracts_params["$limit"] == 5
    # Ensure no PII columns are requested
    selected_cols = set(contracts_params["$select"].split(","))
    assert "documento_proveedor" not in selected_cols
    assert "nombre_representante_legal" not in selected_cols

    # Verify Execution API calls used exact contract IDs
    exec_calls = session.calls[1:]
    assert [params["identificadorcontrato"] for _, params in exec_calls] == [
        "CO1.PCCNTR.SYNTH001",
        "CO1.PCCNTR.SYNTH002",
    ]

    # Verify required output behavior
    assert "Matches found: 1" in captured
    assert "CO1.PCCNTR.SYNTH001" in captured
    assert "CO1.PCCNTR.OTHER999" not in captured
    assert "No execution data for ID" in captured


def test_fetch_closed_contracts_goods_only_filter() -> None:
    mod = _load_script_module()
    session = _FakeSession([], {})

    mod.fetch_closed_contracts(limit=5, goods_only=True, session=session)
    _, params = session.calls[0]
    assert "estado_contrato = 'Cerrado'" in params["$where"]
    assert "tipo_de_contrato IN ('Compraventa', 'Suministros')" in params["$where"]
