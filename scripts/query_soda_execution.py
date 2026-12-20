#!/usr/bin/env python3
"""Identify one contract ID from ./data/contracts.csv (if non-empty) or
./data/samples/contracts_sample.json and query the SECOP II Execution dataset
(mfmm-jqmq) via the Socrata / SODA API.

Primary requested query:
    https://www.datos.gov.co/api/views/mfmm-jqmq/rows.json?accessType=DOWNLOAD&q=<contract_id>

Because Socrata's `/api/views/<id>/rows.json?accessType=DOWNLOAD` endpoint can
ignore `q=` and stream the entire multi-GB dataset, this script reads responses
in bounded chunks (`--max-bytes`, default 5 MiB) so it never exhausts memory.
It also performs a SODA 2.1 resource API check (`/resource/mfmm-jqmq.json`)
using exact key filtering (`identificadorcontrato`) and `$q` so match presence
is verified accurately without downloading unnecessary columns or PII.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import re
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

VIEWS_ROWS_URL = "https://www.datos.gov.co/api/views/mfmm-jqmq/rows.json"
SODA_RESOURCE_URL = "https://www.datos.gov.co/resource/mfmm-jqmq.json"

GOODS_CONTRACT_TYPES = frozenset({"Compraventa", "Suministros"})

SAFE_CONTRACT_FIELDS = (
    "id_contrato",
    "proceso_de_compra",
    "tipo_de_contrato",
    "estado_contrato",
    "fecha_de_firma",
    "fecha_de_inicio_del_contrato",
    "fecha_de_fin_del_contrato",
    "valor_del_contrato",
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

CONTRACT_ID_PATTERN = re.compile(r"CO1\.PCCNTR\.\d+")


def pick_contract_from_csv(
    csv_path: Path, explicit_id: str | None = None
) -> tuple[str, dict[str, Any], str]:
    """Stream ./data/contracts.csv to select one contract ID without loading all rows."""
    fallback_row: dict[str, Any] | None = None
    goods_row: dict[str, Any] | None = None

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"{csv_path} has no header row.")

        id_col = next(
            (c for c in ("ID Contrato", "id_contrato") if c in reader.fieldnames), None
        )
        type_col = next(
            (c for c in ("Tipo de Contrato", "tipo_de_contrato") if c in reader.fieldnames),
            None,
        )
        status_col = next(
            (c for c in ("Estado Contrato", "estado_contrato") if c in reader.fieldnames),
            None,
        )
        if not id_col:
            raise ValueError(f"Could not find contract ID column in {csv_path}: {reader.fieldnames}")

        for row in reader:
            cid = (row.get(id_col) or "").strip()
            if not cid:
                continue
            if explicit_id:
                if cid == explicit_id.strip():
                    return cid, _sanitize_csv_contract(row), f"Explicit --contract-id from {csv_path}"
                continue

            if fallback_row is None:
                fallback_row = row

            ctype = (row.get(type_col) or "").strip() if type_col else ""
            cstatus = (row.get(status_col) or "").strip().casefold() if status_col else ""
            if ctype in GOODS_CONTRACT_TYPES and cstatus == "cerrado":
                return (
                    cid,
                    _sanitize_csv_contract(row),
                    f"First closed goods/supply contract in {csv_path}",
                )
            if ctype in GOODS_CONTRACT_TYPES and goods_row is None:
                goods_row = row

    if explicit_id:
        raise ValueError(f"Contract ID '{explicit_id}' not found in {csv_path}.")
    if goods_row is not None:
        cid = (goods_row.get(id_col) or "").strip()
        return cid, _sanitize_csv_contract(goods_row), f"First goods/supply contract in {csv_path}"
    if fallback_row is not None:
        cid = (fallback_row.get(id_col) or "").strip()
        return cid, _sanitize_csv_contract(fallback_row), f"First contract in {csv_path}"
    raise ValueError(f"No data rows found in {csv_path}.")


def _sanitize_csv_contract(row: dict[str, Any]) -> dict[str, Any]:
    mapping = {
        "ID Contrato": "id_contrato",
        "id_contrato": "id_contrato",
        "Proceso de Compra": "proceso_de_compra",
        "proceso_de_compra": "proceso_de_compra",
        "Tipo de Contrato": "tipo_de_contrato",
        "tipo_de_contrato": "tipo_de_contrato",
        "Estado Contrato": "estado_contrato",
        "estado_contrato": "estado_contrato",
        "Fecha de Firma": "fecha_de_firma",
        "fecha_de_firma": "fecha_de_firma",
        "Fecha de Inicio del Contrato": "fecha_de_inicio_del_contrato",
        "fecha_de_inicio_del_contrato": "fecha_de_inicio_del_contrato",
        "Fecha de Fin del Contrato": "fecha_de_fin_del_contrato",
        "fecha_de_fin_del_contrato": "fecha_de_fin_del_contrato",
    }
    out: dict[str, Any] = {}
    for src, dst in mapping.items():
        if src in row and dst not in out:
            out[dst] = row[src]
    return out


def pick_contract_from_sample(
    sample_path: Path, explicit_id: str | None = None
) -> tuple[str, dict[str, Any], str]:
    """Select one contract ID from ./data/samples/contracts_sample.json."""
    with sample_path.open("r", encoding="utf-8") as handle:
        rows = json.load(handle)
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"Expected non-empty JSON array in {sample_path}")

    def sanitize(row: dict[str, Any]) -> dict[str, Any]:
        return {k: row.get(k) for k in SAFE_CONTRACT_FIELDS if k in row}

    if explicit_id:
        target = explicit_id.strip()
        for row in rows:
            if str(row.get("id_contrato", "")).strip() == target:
                return target, sanitize(row), f"Explicit --contract-id from {sample_path}"
        raise ValueError(f"Contract ID '{target}' not found in {sample_path}.")

    for row in rows:
        if (
            row.get("tipo_de_contrato") in GOODS_CONTRACT_TYPES
            and str(row.get("estado_contrato", "")).strip().casefold() == "cerrado"
        ):
            return (
                str(row["id_contrato"]).strip(),
                sanitize(row),
                f"First closed goods/supply contract (Compraventa/Suministros) in {sample_path}",
            )

    for row in rows:
        if row.get("tipo_de_contrato") in GOODS_CONTRACT_TYPES:
            return (
                str(row["id_contrato"]).strip(),
                sanitize(row),
                f"First goods/supply contract in {sample_path}",
            )

    first = rows[0]
    return str(first["id_contrato"]).strip(), sanitize(first), f"First contract in {sample_path}"


def query_views_rows_download(
    contract_id: str, timeout: int = 30, max_bytes: int = 5 * 1024 * 1024
) -> dict[str, Any]:
    """Query the exact requested views rows.json endpoint safely with bounded reads."""
    query_str = urllib.parse.urlencode({"accessType": "DOWNLOAD", "q": contract_id})
    url = f"{VIEWS_ROWS_URL}?{query_str}"
    req = urllib.request.Request(url, headers={"User-Agent": "DealProofAI-Research/1.0"})

    result: dict[str, Any] = {
        "url": url,
        "status": None,
        "content_type": None,
        "content_length": None,
        "bytes_read": 0,
        "truncated_at_cap": False,
        "error": None,
        "total_rows_returned": None,
        "exact_contract_matches": None,
        "sample_rows": [],
        "observed_ids_in_stream": [],
    }

    chunks: list[bytes] = []
    bytes_read = 0
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            result["status"] = resp.status
            result["content_type"] = resp.headers.get("Content-Type")
            result["content_length"] = resp.headers.get("Content-Length")
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                chunks.append(chunk)
                bytes_read += len(chunk)
                if bytes_read >= max_bytes:
                    result["truncated_at_cap"] = True
                    break
    except urllib.error.HTTPError as exc:
        result["status"] = exc.code
        body = ""
        try:
            body = exc.read(512).decode("utf-8", errors="replace").strip()
        except Exception:
            pass
        result["error"] = f"HTTPError {exc.code}: {exc.reason}" + (f" | body: {body}" if body else "")
        return result
    except urllib.error.URLError as exc:
        result["error"] = f"URLError: {exc.reason}"
        return result
    except TimeoutError:
        result["error"] = f"Timeout after {timeout}s"
        return result

    result["bytes_read"] = bytes_read
    raw_text = b"".join(chunks).decode("utf-8", errors="replace")

    if result["truncated_at_cap"]:
        # Stream exceeded cap: inspect contract IDs appearing in the partial data section.
        data_marker = raw_text.find('"data"')
        search_slice = raw_text[data_marker:] if data_marker != -1 else raw_text
        ids_seen = list(dict.fromkeys(CONTRACT_ID_PATTERN.findall(search_slice)))
        result["observed_ids_in_stream"] = ids_seen[:10]
        result["exact_contract_matches"] = contract_id in ids_seen
        return result

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        result["error"] = f"JSONDecodeError: {exc}"
        return result

    if isinstance(payload, dict) and "data" in payload:
        columns = payload.get("meta", {}).get("view", {}).get("columns", [])
        col_names = [c.get("fieldName") or c.get("name") or f"col_{i}" for i, c in enumerate(columns)]
        rows = payload.get("data", [])
        result["total_rows_returned"] = len(rows)

        matched_rows: list[dict[str, Any]] = []
        observed_ids: list[str] = []
        for raw_row in rows:
            if not isinstance(raw_row, list):
                continue
            mapped = {
                col_names[i]: raw_row[i]
                for i in range(min(len(col_names), len(raw_row)))
                if col_names[i] in SAFE_EXECUTION_FIELDS
            }
            cid = str(mapped.get("identificadorcontrato", "")).strip()
            if cid and cid not in observed_ids and len(observed_ids) < 10:
                observed_ids.append(cid)
            if cid == contract_id:
                matched_rows.append(mapped)

        result["observed_ids_in_stream"] = observed_ids
        result["exact_contract_matches"] = len(matched_rows)
        result["sample_rows"] = matched_rows[:5]
    elif isinstance(payload, list):
        result["total_rows_returned"] = len(payload)
        matched_rows = [
            {k: r.get(k) for k in SAFE_EXECUTION_FIELDS if k in r}
            for r in payload
            if isinstance(r, dict) and str(r.get("identificadorcontrato", "")).strip() == contract_id
        ]
        result["exact_contract_matches"] = len(matched_rows)
        result["sample_rows"] = matched_rows[:5]
    else:
        result["error"] = f"Unexpected JSON payload type: {type(payload).__name__}"

    return result


def query_soda_resource(
    contract_id: str, mode: str = "exact", timeout: int = 30
) -> dict[str, Any]:
    """Query SODA 2.1 resource endpoint (/resource/mfmm-jqmq.json) for ground-truth verification."""
    if mode == "exact":
        params = {
            "$select": ",".join(SAFE_EXECUTION_FIELDS),
            "identificadorcontrato": contract_id,
            "$limit": "100",
        }
    elif mode == "q":
        params = {
            "$select": ",".join(SAFE_EXECUTION_FIELDS),
            "$q": contract_id,
            "$limit": "100",
        }
    else:
        raise ValueError(f"Unsupported mode: {mode}")

    url = f"{SODA_RESOURCE_URL}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "DealProofAI-Research/1.0"})
    out: dict[str, Any] = {
        "url": url,
        "status": None,
        "error": None,
        "row_count": None,
        "exact_contract_matches": None,
        "sample_rows": [],
    }
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            out["status"] = resp.status
            payload = json.loads(resp.read().decode("utf-8"))
        if not isinstance(payload, list):
            out["error"] = f"Unexpected non-list response: {type(payload).__name__}"
            return out
        out["row_count"] = len(payload)
        exact = [
            {k: r.get(k) for k in SAFE_EXECUTION_FIELDS if k in r}
            for r in payload
            if str(r.get("identificadorcontrato", "")).strip() == contract_id
        ]
        out["exact_contract_matches"] = len(exact)
        out["sample_rows"] = exact[:5]
    except urllib.error.HTTPError as exc:
        out["status"] = exc.code
        body = ""
        try:
            body = exc.read(512).decode("utf-8", errors="replace").strip()
        except Exception:
            pass
        out["error"] = f"HTTPError {exc.code}: {exc.reason}" + (f" | body: {body}" if body else "")
    except urllib.error.URLError as exc:
        out["error"] = f"URLError: {exc.reason}"
    except TimeoutError:
        out["error"] = f"Timeout after {timeout}s"
    except json.JSONDecodeError as exc:
        out["error"] = f"JSONDecodeError: {exc}"
    return out


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Pick one contract ID and query SECOP II Execution dataset (mfmm-jqmq) via SODA API."
    )
    parser.add_argument(
        "--contracts-csv",
        type=Path,
        default=Path("data/contracts.csv"),
        help="Path to full contracts.csv (used if present and non-empty).",
    )
    parser.add_argument(
        "--contracts-sample",
        type=Path,
        default=Path("data/samples/contracts_sample.json"),
        help="Fallback sample JSON path when contracts.csv is missing or empty.",
    )
    parser.add_argument(
        "--contract-id",
        type=str,
        default=None,
        help="Optional explicit contract ID to select and query.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="HTTP timeout in seconds.",
    )
    parser.add_argument(
        "--max-bytes",
        type=int,
        default=5 * 1024 * 1024,
        help="Safety byte limit for /api/views/mfmm-jqmq/rows.json?accessType=DOWNLOAD&q=...",
    )
    args = parser.parse_args()

    # Step 1: Select one contract ID from ./data/contracts.csv (if non-empty) or sample.
    if args.contracts_csv.exists() and args.contracts_csv.stat().st_size > 0:
        source_used = str(args.contracts_csv)
        contract_id, metadata, reason = pick_contract_from_csv(args.contracts_csv, args.contract_id)
    else:
        csv_note = (
            f"{args.contracts_csv} exists but is 0 bytes"
            if args.contracts_csv.exists()
            else f"{args.contracts_csv} does not exist"
        )
        source_used = f"{args.contracts_sample} (fallback; {csv_note})"
        contract_id, metadata, reason = pick_contract_from_sample(
            args.contracts_sample, args.contract_id
        )

    print("=== 1. Selected Contract ID ===")
    print(f"Source: {source_used}")
    print(f"Contract ID: {contract_id}")
    print(f"Reason: {reason}")
    print(json.dumps(metadata, indent=2, ensure_ascii=False))

    # Step 2: Query exact requested Views rows.json URL.
    print("\n=== 2. Querying Requested Views Endpoint (rows.json?accessType=DOWNLOAD&q=...) ===")
    views_res = query_views_rows_download(
        contract_id, timeout=args.timeout, max_bytes=args.max_bytes
    )
    print(json.dumps(views_res, indent=2, ensure_ascii=False))

    # Step 3: Cross-check via SODA 2.1 Resource API (/resource/mfmm-jqmq.json).
    print("\n=== 3. Cross-Check via SODA 2.1 Resource API (/resource/mfmm-jqmq.json) ===")
    exact_res = query_soda_resource(contract_id, mode="exact", timeout=args.timeout)
    print("[Exact key filter: identificadorcontrato=<id>]")
    print(json.dumps(exact_res, indent=2, ensure_ascii=False))

    q_res = query_soda_resource(contract_id, mode="q", timeout=args.timeout)
    print("\n[Full-text filter: $q=<id>]")
    print(json.dumps(q_res, indent=2, ensure_ascii=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
