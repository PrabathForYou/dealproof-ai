#!/usr/bin/env python3
"""Inspect and inner-join SECOP II contracts and execution JSON samples.

Reads `./data/samples/contracts_sample.json` and `./data/samples/execution_sample.json`
without modifying them, infers the common contract identifier when `contract_id`
is absent, performs an exact string-key inner join, reports match counts, and
displays a sanitized (PII-free) example mapping.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from typing import Any

# SECOP II contract identifier pattern (e.g., CO1.PCCNTR.2211462)
SECOP2_CONTRACT_ID_RE = re.compile(r"^CO1\.PCCNTR\.\d+$")

# Non-PII contract fields retained for sanitized output (omits national IDs,
# bank details, personal addresses, and personal/representative names).
SAFE_CONTRACT_FIELDS = (
    "id_contrato",
    "proceso_de_compra",
    "referencia_del_contrato",
    "tipo_de_contrato",
    "estado_contrato",
    "modalidad_de_contratacion",
    "codigo_de_categoria_principal",
    "codigo_entidad",
    "codigo_proveedor",
    "nombre_entidad",
    "departamento",
    "ciudad",
    "fecha_de_firma",
    "fecha_de_inicio_del_contrato",
    "fecha_de_fin_del_contrato",
    "duraci_n_del_contrato",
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

CONTRACT_ID_NAME_HINTS = (
    "contract_id",
    "id_contrato",
    "identificadorcontrato",
    "identificador_del_contrato",
    "id_del_contrato",
)


def load_json_records(path: Path) -> list[dict[str, Any]]:
    """Load a JSON array of objects from disk."""
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
        raise ValueError(f"Expected a JSON array of objects in {path}")
    return data


def summarize_schema(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Return structural metadata for a list of JSON objects."""
    all_keys: set[str] = set()
    for row in records:
        all_keys.update(row.keys())

    sorted_keys = sorted(all_keys)
    always_present = [k for k in sorted_keys if all(k in row for row in records)]
    optional_keys = {
        k: sum(1 for row in records if k in row)
        for k in sorted_keys
        if k not in always_present
    }
    non_str_types = {
        k: sorted({type(row[k]).__name__ for row in records if k in row})
        for k in sorted_keys
    }
    non_str_types = {k: v for k, v in non_str_types.items() if v != ["str"]}

    return {
        "record_count": len(records),
        "total_keys": len(sorted_keys),
        "always_present_count": len(always_present),
        "optional_keys": optional_keys,
        "non_str_fields": non_str_types,
        "keys": sorted_keys,
    }


def _pattern_match_rate(records: list[dict[str, Any]], key: str) -> float:
    values = [str(row[key]).strip() for row in records if key in row and row[key] is not None]
    if not values:
        return 0.0
    matches = sum(1 for val in values if SECOP2_CONTRACT_ID_RE.match(val))
    return matches / len(values)


def infer_join_keys(
    contracts: list[dict[str, Any]],
    execution: list[dict[str, Any]],
    preferred_key: str = "contract_id",
) -> tuple[str, str, str]:
    """Infer the join key pair between contracts and execution records.

    Priority:
      1. Exact `preferred_key` present in both datasets.
      2. Exact field-name overlap matching known contract ID hints.
      3. Value-pattern match (`CO1.PCCNTR.<digits>`) + contract-ID name hints.

    Returns:
      (contract_key, execution_key, rationale)
    """
    c_keys = set().union(*(row.keys() for row in contracts)) if contracts else set()
    e_keys = set().union(*(row.keys() for row in execution)) if execution else set()

    if preferred_key in c_keys and preferred_key in e_keys:
        return (
            preferred_key,
            preferred_key,
            f"Exact common field '{preferred_key}' present in both files.",
        )

    exact_common = sorted(c_keys & e_keys)
    for hint in CONTRACT_ID_NAME_HINTS:
        if hint in exact_common:
            return (hint, hint, f"Exact common contract identifier field '{hint}'.")

    c_pattern_candidates = [
        (key, _pattern_match_rate(contracts, key))
        for key in sorted(c_keys)
        if _pattern_match_rate(contracts, key) >= 0.8
    ]
    e_pattern_candidates = [
        (key, _pattern_match_rate(execution, key))
        for key in sorted(e_keys)
        if _pattern_match_rate(execution, key) >= 0.8
    ]

    if c_pattern_candidates and e_pattern_candidates:
        c_pattern_candidates.sort(
            key=lambda item: (item[0] in CONTRACT_ID_NAME_HINTS, item[1]),
            reverse=True,
        )
        e_pattern_candidates.sort(
            key=lambda item: (item[0] in CONTRACT_ID_NAME_HINTS, item[1]),
            reverse=True,
        )
        c_key, c_rate = c_pattern_candidates[0]
        e_key, e_rate = e_pattern_candidates[0]
        return (
            c_key,
            e_key,
            (
                f"'{preferred_key}' not found and exact common keys={exact_common}; "
                f"inferred via shared CO1.PCCNTR.<digits> identifier namespace "
                f"({c_key}: {c_rate:.0%} match, {e_key}: {e_rate:.0%} match)."
            ),
        )

    c_hint = next((k for k in CONTRACT_ID_NAME_HINTS if k in c_keys), None)
    e_hint = next((k for k in CONTRACT_ID_NAME_HINTS if k in e_keys), None)
    if c_hint and e_hint:
        return (
            c_hint,
            e_hint,
            f"'{preferred_key}' not found; inferred via contract-ID field name hints.",
        )

    raise ValueError("Unable to infer common contract identifier fields.")


def inner_join_records(
    contracts: list[dict[str, Any]],
    execution: list[dict[str, Any]],
    contract_key: str,
    execution_key: str,
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """Perform an exact string-key inner join (supports 1-to-many and many-to-many)."""
    contracts_by_id: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for c_row in contracts:
        raw_id = c_row.get(contract_key)
        if raw_id is not None and str(raw_id).strip() != "":
            contracts_by_id[str(raw_id).strip()].append(c_row)

    joined: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for e_row in execution:
        raw_id = e_row.get(execution_key)
        if raw_id is None:
            continue
        key = str(raw_id).strip()
        if key in contracts_by_id:
            for c_row in contracts_by_id[key]:
                joined.append((c_row, e_row))
    return joined


def build_mapped_record(
    contract_row: dict[str, Any],
    execution_row: dict[str, Any],
    contract_key: str,
    execution_key: str,
    *,
    matched: bool,
) -> dict[str, Any]:
    """Construct a sanitized (PII-free) mapped representation of a contract + execution pair."""
    contract_summary = {
        field: contract_row.get(field)
        for field in SAFE_CONTRACT_FIELDS
        if field in contract_row
    }
    url_obj = contract_row.get("urlproceso")
    if isinstance(url_obj, dict) and "url" in url_obj:
        contract_summary["urlproceso"] = url_obj["url"]

    execution_summary = {
        field: execution_row.get(field)
        for field in EXECUTION_FIELDS
        if field in execution_row
    }

    return {
        "mapping_type": "empirical_inner_join_match" if matched else "unmatched_schema_illustration",
        "join_key_mapping": {
            f"contracts.{contract_key}": contract_row.get(contract_key),
            f"execution.{execution_key}": execution_row.get(execution_key),
            "keys_equal": str(contract_row.get(contract_key, "")).strip()
            == str(execution_row.get(execution_key, "")).strip(),
        },
        "contract_source": {
            "dataset_id": "jbjy-vk9h",
            "fields": contract_summary,
        },
        "execution_source": {
            "dataset_id": "mfmm-jqmq",
            "fields": execution_summary,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect and inner-join contracts_sample.json and execution_sample.json."
    )
    parser.add_argument(
        "--contracts",
        type=Path,
        default=Path("data/samples/contracts_sample.json"),
        help="Path to contracts JSON sample.",
    )
    parser.add_argument(
        "--execution",
        type=Path,
        default=Path("data/samples/execution_sample.json"),
        help="Path to execution JSON sample.",
    )
    args = parser.parse_args()

    contracts = load_json_records(args.contracts)
    execution = load_json_records(args.execution)

    c_schema = summarize_schema(contracts)
    e_schema = summarize_schema(execution)
    exact_common_keys = sorted(set(c_schema["keys"]) & set(e_schema["keys"]))

    contract_key, execution_key, rationale = infer_join_keys(contracts, execution)

    c_ids = [str(r[contract_key]).strip() for r in contracts if r.get(contract_key)]
    e_ids = [str(r[execution_key]).strip() for r in execution if r.get(execution_key)]

    joined = inner_join_records(contracts, execution, contract_key, execution_key)
    matched_contract_ids = sorted(
        {str(c[contract_key]).strip() for c, _ in joined}
    )

    print("=== Sample Structure Summary ===")
    print(
        f"Contracts ({args.contracts}): {c_schema['record_count']} records, "
        f"{c_schema['total_keys']} keys ({c_schema['always_present_count']} always present, "
        f"{len(c_schema['optional_keys'])} optional)"
    )
    print(f"  Non-string fields: {c_schema['non_str_fields']}")
    print(f"  Unique {contract_key}: {len(set(c_ids))} / {len(c_ids)}")
    print(f"  tipo_de_contrato distribution: {dict(Counter(r.get('tipo_de_contrato') for r in contracts))}")

    print(
        f"Execution ({args.execution}): {e_schema['record_count']} records, "
        f"{e_schema['total_keys']} keys ({e_schema['always_present_count']} always present, "
        f"{len(e_schema['optional_keys'])} optional)"
    )
    print(f"  Non-string fields: {e_schema['non_str_fields']}")
    print(f"  Unique {execution_key}: {len(set(e_ids))} / {len(e_ids)}")
    print(f"  tipoejecucion distribution: {dict(Counter(r.get('tipoejecucion') for r in execution))}")
    print(f"  Exact common key names between files: {exact_common_keys}")

    print("\n=== Join Key Inference & Inner Join Result ===")
    print(f"Inferred join keys: contracts.{contract_key} == execution.{execution_key}")
    print(f"Rationale: {rationale}")
    print(f"Matching joined records: {len(joined)}")
    print(f"Unique matching contract IDs: {len(matched_contract_ids)}")

    print("\n=== Example Mapping (PII-omitted) ===")
    if joined:
        example = build_mapped_record(
            joined[0][0], joined[0][1], contract_key, execution_key, matched=True
        )
        print(json.dumps(example, indent=2, ensure_ascii=False))
    elif contracts and execution:
        print(
            "No empirical matches exist between these two sample files (0 overlapping IDs).\n"
            "Showing an explicitly labeled UNMATCHED schema-level mapping illustration "
            "using the first record of each file:"
        )
        illustration = build_mapped_record(
            contracts[0], execution[0], contract_key, execution_key, matched=False
        )
        print(json.dumps(illustration, indent=2, ensure_ascii=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
