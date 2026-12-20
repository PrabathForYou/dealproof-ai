#!/usr/bin/env python3
"""Query 5 'Cerrado' (Closed) SECOP II contracts (jbjy-vk9h) and check each
contract ID against the SECOP II Execution API (mfmm-jqmq).

Selects only non-PII fields, preserves contract IDs as strings, and verifies
exact agreement-level key linkage (`id_contrato` -> `identificadorcontrato`).
Note: an agreement-level join does not establish an obligation-level match, and
absence of execution records does not prove that nothing was delivered.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

import requests

CONTRACTS_API_URL = "https://www.datos.gov.co/resource/jbjy-vk9h.json"
EXECUTION_API_URL = "https://www.datos.gov.co/resource/mfmm-jqmq.json"
DEFAULT_TIMEOUT_SECONDS = 30

SAFE_CONTRACT_FIELDS = (
    "id_contrato",
    "proceso_de_compra",
    "tipo_de_contrato",
    "estado_contrato",
    "fecha_de_inicio_del_contrato",
    "fecha_de_fin_del_contrato",
)

SAFE_EXECUTION_FIELDS = (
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


def fetch_closed_contracts(
    limit: int = 5,
    goods_only: bool = False,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
    session: requests.Session | None = None,
) -> list[dict[str, Any]]:
    """Query the Contracts SODA API (jbjy-vk9h) for 'Cerrado' contracts."""
    where_clause = "estado_contrato = 'Cerrado' AND id_contrato IS NOT NULL"
    if goods_only:
        where_clause += " AND tipo_de_contrato IN ('Compraventa', 'Suministros')"

    params = {
        "$select": ",".join(SAFE_CONTRACT_FIELDS),
        "$where": where_clause,
        "$limit": limit,
    }
    client = session or requests
    response = client.get(CONTRACTS_API_URL, params=params, timeout=timeout)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, list):
        raise ValueError(
            f"Unexpected response type from Contracts API (jbjy-vk9h): {type(payload).__name__}"
        )
    return payload


def fetch_execution_by_contract_id(
    contract_id: str,
    execution_limit: int = 100,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
    session: requests.Session | None = None,
) -> list[dict[str, Any]]:
    """Query the Execution SODA API (mfmm-jqmq) for one exact contract ID."""
    target_id = str(contract_id).strip()
    params = {
        "$select": ",".join(SAFE_EXECUTION_FIELDS),
        "identificadorcontrato": target_id,
        "$limit": execution_limit,
    }
    client = session or requests
    response = client.get(EXECUTION_API_URL, params=params, timeout=timeout)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, list):
        raise ValueError(
            f"Unexpected response type from Execution API (mfmm-jqmq): {type(payload).__name__}"
        )
    return [
        row
        for row in payload
        if isinstance(row, dict)
        and str(row.get("identificadorcontrato", "")).strip() == target_id
    ]


def run_linkage_check(
    limit: int = 5,
    goods_only: bool = False,
    execution_limit: int = 100,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
    session: requests.Session | None = None,
) -> list[dict[str, Any]]:
    """Fetch closed contracts, query execution records for each, and print results."""
    contracts = fetch_closed_contracts(
        limit=limit,
        goods_only=goods_only,
        timeout=timeout,
        session=session,
    )
    if not contracts:
        print("No 'Cerrado' contracts returned by Contracts API (jbjy-vk9h).")
        return []

    print(f"Fetched {len(contracts)} 'Cerrado' contract(s) from jbjy-vk9h.\n")
    results: list[dict[str, Any]] = []
    matched_contracts = 0

    for idx, contract in enumerate(contracts, start=1):
        contract_id = str(contract.get("id_contrato", "")).strip()
        contract_type = contract.get("tipo_de_contrato", "N/A")
        contract_status = contract.get("estado_contrato", "N/A")
        print(
            f"[{idx}/{len(contracts)}] Contract ID: {contract_id} "
            f"| Type: {contract_type} | Status: {contract_status}"
        )

        if not contract_id:
            print("No execution data for ID")
            results.append({"contract": contract, "matches": []})
            continue

        matches = fetch_execution_by_contract_id(
            contract_id,
            execution_limit=execution_limit,
            timeout=timeout,
            session=session,
        )
        results.append({"contract": contract, "matches": matches})

        if matches:
            matched_contracts += 1
            print(f"Matches found: {len(matches)}")
            print(json.dumps(matches, indent=2, ensure_ascii=False))
        else:
            print("No execution data for ID")
        print()

    unmatched_contracts = len(contracts) - matched_contracts
    print(
        f"Summary: checked {len(contracts)} 'Cerrado' contract(s); "
        f"{matched_contracts} matched in mfmm-jqmq, "
        f"{unmatched_contracts} had no execution data."
    )
    return results


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Query 'Cerrado' contracts from jbjy-vk9h and look up execution "
            "records in mfmm-jqmq by exact contract ID."
        )
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="Number of 'Cerrado' contracts to fetch (default: 5).",
    )
    parser.add_argument(
        "--goods-only",
        action="store_true",
        help="Restrict contracts to goods/supply types (Compraventa, Suministros).",
    )
    parser.add_argument(
        "--execution-limit",
        type=int,
        default=100,
        help="Maximum execution rows to retrieve per contract ID (default: 100).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT_SECONDS,
        help=f"HTTP timeout in seconds (default: {DEFAULT_TIMEOUT_SECONDS}).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    with requests.Session() as session:
        session.headers.update({"User-Agent": "DealProofAI-LinkageCheck/1.0"})
        try:
            run_linkage_check(
                limit=args.limit,
                goods_only=args.goods_only,
                execution_limit=args.execution_limit,
                timeout=args.timeout,
                session=session,
            )
        except requests.RequestException as exc:
            print(f"API request failed: {exc}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
