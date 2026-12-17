#!/usr/bin/env python3
"""Recover SECOP II contract metadata for receipt-bearing agreements via datos.gov.co SODA API.

Reads the local read-only execution.csv using DuckDB to identify distinct contract IDs
with 'Recepción de artículos' rows, then queries the official Socrata API (jbjy-vk9h)
in batches, selecting only non-PII columns and writing derived outputs under
data/processed/secop2_recovered/.
"""

from __future__ import annotations

import json
import os
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import duckdb

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = pathlib.Path("/media/prabath/E67819907819609B/uni/5th year/FYP/datasets")
DATA_DIR = pathlib.Path(os.environ.get("DEALPROOF_DATA_DIR", str(DEFAULT_DATA_DIR)))
OUT_DIR = REPO_ROOT / "data" / "processed" / "secop2_recovered"

SODA_ENDPOINT = "https://www.datos.gov.co/resource/jbjy-vk9h.json"
SELECT_COLS = [
    "id_contrato",
    "proceso_de_compra",
    "referencia_del_contrato",
    "tipo_de_contrato",
    "estado_contrato",
    "objeto_del_contrato",
    "descripcion_del_proceso",
    "codigo_proveedor",
    "codigo_entidad",
    "fecha_de_firma",
    "fecha_de_inicio_del_contrato",
    "fecha_de_fin_del_contrato",
    "condiciones_de_entrega",
    "urlproceso",
    "ultima_actualizacion",
    "dias_adicionados",
    "valor_del_contrato",
    "documentos_tipo",
    "descripcion_documentos_tipo",
]

BATCH_SIZE = 100
SLEEP_SECONDS = 0.15
MAX_RETRIES = 4


def extract_receipt_contract_ids(execution_csv: pathlib.Path, out_ids_path: pathlib.Path) -> list[str]:
    """Extract distinct contract IDs with 'Recepción de artículos' from execution.csv."""
    con = duckdb.connect()
    con.execute("PRAGMA memory_limit='1GB';")
    con.execute("PRAGMA threads=2;")
    query = """
        SELECT DISTINCT trim("Identificador del Contrato") AS id_contrato
        FROM read_csv(?, header=true, all_varchar=true)
        WHERE "Tipo de Ejecucion" = 'Recepción de artículos'
          AND trim("Identificador del Contrato") <> ''
        ORDER BY 1
    """
    rows = con.execute(query, [str(execution_csv)]).fetchall()
    con.close()
    ids = [r[0] for r in rows]
    out_ids_path.write_text("\n".join(ids) + "\n", encoding="utf-8")
    return ids


def fetch_batch(batch_ids: list[str]) -> list[dict]:
    """Fetch a batch of contract records from Socrata SODA API."""
    quoted = ",".join("'" + cid.replace("'", "''") + "'" for cid in batch_ids)
    params = urllib.parse.urlencode(
        {
            "$select": ",".join(SELECT_COLS),
            "$where": f"id_contrato in ({quoted})",
            "$limit": str(len(batch_ids) * 2),
        }
    )
    url = f"{SODA_ENDPOINT}?{params}"
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "DealProofAI-Research/1.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            if attempt == MAX_RETRIES:
                raise RuntimeError(f"Failed batch after {MAX_RETRIES} attempts: {exc}") from exc
            time.sleep(1.5 * attempt)
    return []


def normalize_url(val: object) -> str | None:
    if isinstance(val, dict):
        return val.get("url")
    if isinstance(val, str):
        return val
    return None


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    execution_csv = DATA_DIR / "execution.csv"
    if not execution_csv.exists():
        raise FileNotFoundError(f"Missing execution.csv at {execution_csv}")

    ids_path = OUT_DIR / "receipt_contract_ids.txt"
    jsonl_path = OUT_DIR / "recovered_contracts.jsonl"
    parquet_path = OUT_DIR / "recovered_contracts.parquet"
    summary_path = OUT_DIR / "recovery_summary.json"

    print(f"[{datetime.now(timezone.utc).isoformat()}] Extracting receipt contract IDs from {execution_csv}...")
    ids = extract_receipt_contract_ids(execution_csv, ids_path)
    print(f"Found {len(ids)} distinct receipt-bearing contract IDs.")

    # Resume support if jsonl already has fetched IDs
    fetched_ids: set[str] = set()
    if jsonl_path.exists():
        with jsonl_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    rec = json.loads(line)
                    if rec.get("id_contrato"):
                        fetched_ids.add(rec["id_contrato"])
        print(f"Resuming: {len(fetched_ids)} contract records already in {jsonl_path.name}.")

    remaining = [cid for cid in ids if cid not in fetched_ids]
    # Note: some IDs might not exist on datos.gov.co (e.g. deleted/restricted), track failed batches
    total_batches = (len(remaining) + BATCH_SIZE - 1) // BATCH_SIZE
    new_records = 0
    failed_batches = 0

    with jsonl_path.open("a", encoding="utf-8") as out_fh:
        for idx in range(0, len(remaining), BATCH_SIZE):
            batch = remaining[idx : idx + BATCH_SIZE]
            batch_num = idx // BATCH_SIZE + 1
            try:
                rows = fetch_batch(batch)
                for row in rows:
                    row["urlproceso"] = normalize_url(row.get("urlproceso"))
                    out_fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                    new_records += 1
            except Exception as exc:
                failed_batches += 1
                print(f"Batch {batch_num}/{total_batches} error: {exc}")
            if batch_num % 25 == 0 or batch_num == total_batches:
                print(f"Progress: batch {batch_num}/{total_batches}, new_records={new_records}, failed_batches={failed_batches}")
            time.sleep(SLEEP_SECONDS)

    # Load into DuckDB, deduplicate by id_contrato, export Parquet, and compute stats
    con = duckdb.connect()
    con.execute("PRAGMA memory_limit='1GB';")
    con.execute("PRAGMA threads=2;")
    con.execute(
        f"""
        COPY (
            SELECT DISTINCT ON (id_contrato) *
            FROM read_json_auto('{jsonl_path}', format='newline_delimited')
            WHERE id_contrato IS NOT NULL
        ) TO '{parquet_path}' (FORMAT PARQUET);
        """
    )

    total_recovered = con.execute(f"SELECT count(*) FROM read_parquet('{parquet_path}')").fetchone()[0]
    by_type = con.execute(
        f"""
        SELECT coalesce(tipo_de_contrato, '<NULL>') AS tipo, count(*) AS n
        FROM read_parquet('{parquet_path}')
        GROUP BY 1 ORDER BY 2 DESC
        """
    ).fetchall()

    # Join recovered Suministros / Compraventa contracts with execution.csv receipt rows
    goods_stats = con.execute(
        f"""
        WITH goods_contracts AS (
            SELECT id_contrato, tipo_de_contrato, estado_contrato
            FROM read_parquet('{parquet_path}')
            WHERE tipo_de_contrato IN ('Suministros', 'Compraventa')
        ),
        receipts AS (
            SELECT
                trim("Identificador del Contrato") AS id_contrato,
                "Estado del contrato" AS estado_ejecucion,
                "Descripción" AS descripcion,
                "Unidad" AS unidad,
                "Referencia de articulos" AS ref_articulos,
                "Fecha de Entrega Esperada" AS fecha_esperada,
                "Fecha de Entrega Real" AS fecha_real,
                "Cantidad adjudicada" AS cant_adj,
                "Cantidad Recibida" AS cant_rec
            FROM read_csv('{execution_csv}', header=true, all_varchar=true)
            WHERE "Tipo de Ejecucion" = 'Recepción de artículos'
        )
        SELECT
            count(*) AS total_goods_receipt_rows,
            count(DISTINCT r.id_contrato) AS total_goods_agreements,
            count(*) FILTER (
                WHERE r.estado_ejecucion = 'Confirmado'
                  AND r.descripcion IS NOT NULL AND trim(r.descripcion) <> ''
                  AND lower(trim(r.descripcion)) NOT IN ('no aplica', 'n/a', 'na', 'sin descripcion', 'ninguno')
                  AND r.unidad IS NOT NULL AND trim(r.unidad) <> ''
                  AND r.fecha_esperada IS NOT NULL AND trim(r.fecha_esperada) <> ''
                  AND r.fecha_real IS NOT NULL AND trim(r.fecha_real) <> ''
                  AND try_cast(replace(r.cant_adj, ',', '') AS DOUBLE) > 0
                  AND try_cast(replace(r.cant_rec, ',', '') AS DOUBLE) > 0
            ) AS strong_screen_rows,
            count(DISTINCT r.id_contrato) FILTER (
                WHERE r.estado_ejecucion = 'Confirmado'
                  AND r.descripcion IS NOT NULL AND trim(r.descripcion) <> ''
                  AND lower(trim(r.descripcion)) NOT IN ('no aplica', 'n/a', 'na', 'sin descripcion', 'ninguno')
                  AND r.unidad IS NOT NULL AND trim(r.unidad) <> ''
                  AND r.fecha_esperada IS NOT NULL AND trim(r.fecha_esperada) <> ''
                  AND r.fecha_real IS NOT NULL AND trim(r.fecha_real) <> ''
                  AND try_cast(replace(r.cant_adj, ',', '') AS DOUBLE) > 0
                  AND try_cast(replace(r.cant_rec, ',', '') AS DOUBLE) > 0
            ) AS strong_screen_agreements
        FROM receipts r
        INNER JOIN goods_contracts g USING (id_contrato)
        """
    ).fetchone()
    con.close()

    summary = {
        "recovered_at_utc": datetime.now(timezone.utc).isoformat(),
        "receipt_contract_ids_in_execution": len(ids),
        "recovered_unique_contracts": total_recovered,
        "failed_batches": failed_batches,
        "contracts_by_type": [{"tipo_de_contrato": t, "count": n} for t, n in by_type],
        "goods_receipt_join": {
            "total_goods_receipt_rows": goods_stats[0],
            "total_goods_agreements": goods_stats[1],
            "strong_screen_rows": goods_stats[2],
            "strong_screen_agreements": goods_stats[3],
        },
    }
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
