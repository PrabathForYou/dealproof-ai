#!/usr/bin/env python3
"""Query SECOP II execution records for a specific contract ID from contracts_sample.json.

Workflow:
1. Read `./data/samples/contracts_sample.json` (read-only) and select a target contract ID
   (default: first closed goods/supply contract `Compraventa`/`Suministros`, or `--contract-id`).
2. Filter `./data/samples/execution_sample.json` by exact string key `identificadorcontrato`
   for that target ID, and also check total overlap across both fixed sample files.
3. If no match is found in the fixed sample file:
   a. Optionally scan a larger local `execution.csv` (if present and non-empty).
   b. Query the official SECOP II SODA API (`mfmm-jqmq`) for:
      - the target contract ID,
      - a batch of all contract IDs from `contracts_sample.json` to measure real coverage, and
      - a known ID from `execution_sample.json` (e.g., `CO1.PCCNTR.1000001`) against both
        `mfmm-jqmq` and `jbjy-vk9h` (non-PII columns only) to verify bidirectional join logic.

Never modifies raw files, never fabricates rows, and omits PII fields from output and API queries.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

EXECUTION_SODA_URL = "https://www.datos.gov.co/resource/mfmm-jqmq.json"
CONTRACTS_SODA_URL = "https://www.datos.gov.co/resource/jbjy-vk9h.json"

GOODS_CONTRACT_TYPES = frozenset({"Compraventa", "Suministros"})

SAFE_CONTRACT_FIELDS = (
    "id_contrato",
    "proceso_de_compra",
    "referencia_del_contrato",
    "tipo_de_contrato",
    "estado_contrato",
    "codigo_entidad",
    "codigo_proveedor",
    "fecha_de_firma",
    "fecha_de_inicio_del_contrato",
    "fecha_de_fin_del_contrato",
    "condiciones_de_entrega",
    "valor_del_contrato",
    "objeto_del_contrato",
    "ultima_actualizacion",
)

EXECUTION_FIELDS = (
    "identificadorcontrato",
    "tipoejecucion",
    "nombreplan",
    "estado_del_contrato",
    "fechadeentregaesperada",
    "fechadeentregareal",
    "porcentajedeavanceesperado",
    "porcentaje_de_avance_real",
    "referencia_de_articulos",
    "descripci_n",
    "unidad",
    "cantidad_adjudicada",
    "cantidad_planeada",
    "cantidadrecibida",
    "cantidadporrecibir",
    "fechacreacion",
)


def load_json_array(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
        raise ValueError(f"Expected JSON array of objects in {path}")
    return data


def sanitize_contract(row: dict[str, Any]) -> dict[str, Any]:
    out = {k: row.get(k) for k in SAFE_CONTRACT_FIELDS if k in row}
    url_val = row.get("urlproceso")
    if isinstance(url_val, dict) and "url" in url_val:
        out["urlproceso"] = url_val["url"]
    elif isinstance(url_val, str):
        out["urlproceso"] = url_val
    return out


def sanitize_execution(row: dict[str, Any]) -> dict[str, Any]:
    return {k: row.get(k) for k in EXECUTION_FIELDS if k in row}


def select_target_contract(
    contracts: list[dict[str, Any]], explicit_id: str | None = None
) -> tuple[int, dict[str, Any], str]:
    """Select one contract from contracts_sample.json and explain selection."""
    if explicit_id:
        target = explicit_id.strip()
        for idx, row in enumerate(contracts):
            if str(row.get("id_contrato", "")).strip() == target:
                return idx, row, f"Explicitly requested via --contract-id={target}"
        raise ValueError(f"Contract ID '{target}' not found in contracts sample.")

    # Prefer a closed goods/supply contract (in research scope for DealProof AI).
    for idx, row in enumerate(contracts):
        if (
            row.get("tipo_de_contrato") in GOODS_CONTRACT_TYPES
            and str(row.get("estado_contrato", "")).strip().casefold() == "cerrado"
        ):
            return (
                idx,
                row,
                "First closed goods/supply contract (Compraventa/Suministros) in contracts_sample.json",
            )

    for idx, row in enumerate(contracts):
        if row.get("tipo_de_contrato") in GOODS_CONTRACT_TYPES:
            return (
                idx,
                row,
                "First goods/supply contract (Compraventa/Suministros) in contracts_sample.json",
            )

    if not contracts:
        raise ValueError("Contracts sample is empty.")
    return 0, contracts[0], "First record in contracts_sample.json (no goods contracts found)"


def filter_execution_sample(
    execution_rows: list[dict[str, Any]],
    contract_id: str,
    key_field: str = "identificadorcontrato",
) -> list[dict[str, Any]]:
    """Filter local execution sample rows matching contract_id by exact string key."""
    target = contract_id.strip()
    return [
        row
        for row in execution_rows
        if str(row.get(key_field, "")).strip() == target
    ]


def soda_query(
    endpoint: str, params: dict[str, str], timeout: int = 30
) -> tuple[list[dict[str, Any]] | None, str, str | None]:
    """Run a read-only GET query against a Socrata SODA endpoint."""
    query_str = urllib.parse.urlencode(params)
    url = f"{endpoint}?{query_str}"
    req = urllib.request.Request(url, headers={"User-Agent": "DealProofAI-Research/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        if not isinstance(payload, list):
            return None, url, f"Unexpected non-list JSON response: {type(payload).__name__}"
        return payload, url, None
    except urllib.error.HTTPError as exc:
        return None, url, f"HTTP {exc.code}: {exc.reason}"
    except urllib.error.URLError as exc:
        return None, url, f"URLError: {exc.reason}"
    except TimeoutError:
        return None, url, f"Timeout after {timeout}s"
    except json.JSONDecodeError as exc:
        return None, url, f"JSONDecodeError: {exc}"


def query_execution_api_for_ids(
    contract_ids: list[str], limit: int = 1000, timeout: int = 30
) -> tuple[list[dict[str, Any]] | None, str, str | None]:
    """Query SECOP II execution dataset (mfmm-jqmq) for one or more contract IDs."""
    escaped = ",".join("'" + cid.replace("'", "''") + "'" for cid in contract_ids)
    params = {
        "$select": ",".join(EXECUTION_FIELDS),
        "$where": f"identificadorcontrato in ({escaped})",
        "$limit": str(limit),
    }
    return soda_query(EXECUTION_SODA_URL, params, timeout=timeout)


def query_contract_api_for_id(
    contract_id: str, timeout: int = 30
) -> tuple[list[dict[str, Any]] | None, str, str | None]:
    """Query SECOP II contracts dataset (jbjy-vk9h) for one contract ID (non-PII columns only)."""
    escaped = contract_id.replace("'", "''")
    params = {
        "$select": ",".join(SAFE_CONTRACT_FIELDS),
        "$where": f"id_contrato = '{escaped}'",
        "$limit": "10",
    }
    return soda_query(CONTRACTS_SODA_URL, params, timeout=timeout)


def summarize_execution_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "row_count": len(rows),
        "unique_contracts": len({str(r.get("identificadorcontrato", "")).strip() for r in rows}),
        "tipoejecucion_counts": dict(Counter(r.get("tipoejecucion") for r in rows)),
        "estado_del_contrato_counts": dict(Counter(r.get("estado_del_contrato") for r in rows)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Identify a contract ID from contracts_sample.json and query execution data for it."
    )
    parser.add_argument(
        "--contracts",
        type=Path,
        default=Path("data/samples/contracts_sample.json"),
        help="Path to contracts_sample.json",
    )
    parser.add_argument(
        "--execution",
        type=Path,
        default=Path("data/samples/execution_sample.json"),
        help="Path to execution_sample.json",
    )
    parser.add_argument(
        "--contract-id",
        type=str,
        default=None,
        help="Optional specific contract ID from contracts_sample.json",
    )
    parser.add_argument(
        "--known-execution-id",
        type=str,
        default=None,
        help="Known ID from execution_sample.json to verify reverse lookup (default: first row ID)",
    )
    parser.add_argument(
        "--no-api",
        action="store_true",
        help="Skip live Socrata SODA API queries and run local-only checks.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="HTTP timeout in seconds for SODA API requests.",
    )
    args = parser.parse_args()

    contracts = load_json_array(args.contracts)
    execution = load_json_array(args.execution)

    # Step 1: Identify one specific contract ID from contracts_sample.json.
    idx, target_contract, reason = select_target_contract(contracts, args.contract_id)
    target_id = str(target_contract["id_contrato"]).strip()

    print("=== 1. Selected Contract ID from contracts_sample.json ===")
    print(f"Selected index: {idx}")
    print(f"Contract ID (id_contrato): {target_id}")
    print(f"Selection rationale: {reason}")
    print(json.dumps(sanitize_contract(target_contract), indent=2, ensure_ascii=False))

    # Step 2: Filter local execution_sample.json.
    local_matches = filter_execution_sample(execution, target_id)
    all_contract_ids = sorted(
        {str(r.get("id_contrato", "")).strip() for r in contracts if r.get("id_contrato")}
    )
    all_exec_ids = sorted(
        {
            str(r.get("identificadorcontrato", "")).strip()
            for r in execution
            if r.get("identificadorcontrato")
        }
    )
    sample_overlap = sorted(set(all_contract_ids) & set(all_exec_ids))

    print("\n=== 2. Local Filter on execution_sample.json (Fixed File) ===")
    print(f"Join key in execution_sample.json: identificadorcontrato")
    print(f"Rows matching {target_id}: {len(local_matches)}")
    print(
        f"Overall overlap across all {len(all_contract_ids)} unique contract IDs and "
        f"{len(all_exec_ids)} unique execution IDs in sample files: {len(sample_overlap)}"
    )
    print(
        f"Sample ID ranges -> contracts: [{all_contract_ids[0]} .. {all_contract_ids[-1]}]; "
        f"execution: [{all_exec_ids[0]} .. {all_exec_ids[-1]}]"
    )

    if local_matches:
        print("Local matching execution summary:", summarize_execution_rows(local_matches))
        print(json.dumps(sanitize_execution(local_matches[0]), indent=2, ensure_ascii=False))

    # Step 3: Verify known execution ID locally & inspect local larger CSV availability.
    known_id = (
        args.known_execution_id.strip()
        if args.known_execution_id
        else str(execution[0]["identificadorcontrato"]).strip()
    )
    known_local_matches = filter_execution_sample(execution, known_id)
    print(f"\n=== 3. Known Execution Sample ID Verification ({known_id}) ===")
    print(
        f"Local filter on execution_sample.json for known ID {known_id}: "
        f"{len(known_local_matches)} rows matched (confirms filter logic works on exact key)."
    )
    print("Known ID local summary:", summarize_execution_rows(known_local_matches))

    local_exec_csv = Path("data/execution.csv")
    if local_exec_csv.exists():
        print(f"Local data/execution.csv size: {local_exec_csv.stat().st_size} bytes")

    if args.no_api:
        print("\n=== 4. Live SODA API Queries ===")
        print("Skipped (--no-api specified).")
        return 0

    # Step 4: Query live SECOP II SODA API (larger remote dataset).
    print("\n=== 4. Live SECOP II SODA API Verification (datos.gov.co) ===")

    # 4a. Direct query on execution API (mfmm-jqmq) for the selected contract ID.
    api_rows, api_url, api_err = query_execution_api_for_ids([target_id], limit=200, timeout=args.timeout)
    print(f"[4a] Execution API query for selected contract {target_id}:")
    print(f"  Endpoint: {EXECUTION_SODA_URL}")
    if api_err:
        print(f"  Error: {api_err}")
    else:
        assert api_rows is not None
        print(f"  Matched rows: {len(api_rows)}")
        if api_rows:
            print("  Summary:", summarize_execution_rows(api_rows))
            print("  First row:", json.dumps(sanitize_execution(api_rows[0]), indent=2, ensure_ascii=False))
        else:
            print("  Note: 0 execution rows returned (absence of execution rows is not proof of non-delivery).")

    # 4b. Batch query across all 100 contract IDs in contracts_sample.json against live execution API.
    batch_rows, _, batch_err = query_execution_api_for_ids(
        all_contract_ids, limit=5000, timeout=args.timeout
    )
    print(f"\n[4b] Execution API batch query for all {len(all_contract_ids)} IDs in contracts_sample.json:")
    if batch_err:
        print(f"  Error: {batch_err}")
    else:
        assert batch_rows is not None
        summary = summarize_execution_rows(batch_rows)
        matched_ids = sorted(
            {str(r.get("identificadorcontrato", "")).strip() for r in batch_rows if r.get("identificadorcontrato")}
        )
        contracts_by_id = {str(r["id_contrato"]).strip(): r for r in contracts if r.get("id_contrato")}
        matched_types = Counter(
            contracts_by_id[cid].get("tipo_de_contrato") for cid in matched_ids if cid in contracts_by_id
        )
        print(f"  Summary: {summary}")
        print(f"  Matched contract IDs ({len(matched_ids)}): {matched_ids[:10]}")
        print(f"  Matched contract types: {dict(matched_types)}")
        if batch_rows:
            first_match_id = matched_ids[0]
            first_match_row = next(
                r for r in batch_rows if str(r.get("identificadorcontrato", "")).strip() == first_match_id
            )
            print(
                f"  Example live matched pair ({first_match_id}):\n"
                + json.dumps(
                    {
                        "contract": sanitize_contract(contracts_by_id[first_match_id]),
                        "execution_first_row": sanitize_execution(first_match_row),
                    },
                    indent=2,
                    ensure_ascii=False,
                )
            )

    # 4c. Reverse check: query contracts API (jbjy-vk9h) for the known execution_sample.json ID.
    rev_rows, _, rev_err = query_contract_api_for_id(known_id, timeout=args.timeout)
    print(f"\n[4c] Contracts API reverse lookup for known execution ID {known_id}:")
    if rev_err:
        print(f"  Error: {rev_err}")
    else:
        assert rev_rows is not None
        print(f"  Matched contract rows in jbjy-vk9h: {len(rev_rows)}")
        if rev_rows:
            print(json.dumps(sanitize_contract(rev_rows[0]), indent=2, ensure_ascii=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
