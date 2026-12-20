#!/usr/bin/env python3
"""Recover SECOP II modifications (u8cx-r425) for all 3,601 goods-with-receipts agreements."""

from __future__ import annotations

import json
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import duckdb

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
RECOVERED_DIR = REPO_ROOT / "data" / "processed" / "secop2_recovered"
CONTRACTS_PARQUET = RECOVERED_DIR / "recovered_contracts.parquet"

SODA_ENDPOINT = "https://www.datos.gov.co/resource/u8cx-r425.json"
SELECT_COLS = [
    "id_contrato",
    "identificador_modificacion",
    "fecha_de_aprobacion",
    "fecha_creacion",
    "fecha_version",
    "fecha_inicio_contrato",
    "fecha_fin_contrato",
    "descripcion",
    "proposito_modificacion",
    "dias_extendidos",
    "estado_modificacion",
    "numero_version",
    "sustituto_version",
    "version_anterior_del_contrato",
    "valor_modificacion",
]

BATCH_SIZE = 100
SLEEP_SECONDS = 0.15
MAX_RETRIES = 4


def fetch_batch(batch_ids: list[str]) -> list[dict]:
    quoted = ",".join("'" + cid.replace("'", "''") + "'" for cid in batch_ids)
    params = urllib.parse.urlencode(
        {
            "$select": ",".join(SELECT_COLS),
            "$where": f"id_contrato in ({quoted})",
            "$limit": "5000",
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


def main() -> None:
    if not CONTRACTS_PARQUET.exists():
        raise FileNotFoundError(f"Missing {CONTRACTS_PARQUET}")

    con = duckdb.connect()
    goods_ids = [
        r[0]
        for r in con.execute(
            f"""
            SELECT DISTINCT id_contrato
            FROM read_parquet('{CONTRACTS_PARQUET}')
            WHERE tipo_de_contrato IN ('Suministros', 'Compraventa')
            ORDER BY 1
            """
        ).fetchall()
    ]
    con.close()

    jsonl_path = RECOVERED_DIR / "recovered_modifications.jsonl"
    parquet_path = RECOVERED_DIR / "recovered_modifications.parquet"
    summary_path = RECOVERED_DIR / "modifications_recovery_summary.json"

    total_batches = (len(goods_ids) + BATCH_SIZE - 1) // BATCH_SIZE
    all_rows = 0
    failed_batches = 0

    with jsonl_path.open("w", encoding="utf-8") as out_fh:
        for idx in range(0, len(goods_ids), BATCH_SIZE):
            batch = goods_ids[idx : idx + BATCH_SIZE]
            batch_num = idx // BATCH_SIZE + 1
            try:
                rows = fetch_batch(batch)
                for row in rows:
                    out_fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                    all_rows += 1
            except Exception as exc:
                failed_batches += 1
                print(f"Batch {batch_num}/{total_batches} error: {exc}")
            if batch_num % 10 == 0 or batch_num == total_batches:
                print(f"Progress: batch {batch_num}/{total_batches}, rows={all_rows}, failed={failed_batches}")
            time.sleep(SLEEP_SECONDS)

    con = duckdb.connect()
    con.execute("PRAGMA memory_limit='1GB';")
    con.execute("PRAGMA threads=2;")
    if all_rows > 0:
        con.execute(
            f"""
            COPY (
                SELECT DISTINCT *
                FROM read_json_auto('{jsonl_path}', format='newline_delimited')
            ) TO '{parquet_path}' (FORMAT PARQUET);
            """
        )
        stats = con.execute(
            f"""
            SELECT count(*) AS total_rows,
                   count(DISTINCT id_contrato) AS distinct_agreements,
                   count(*) FILTER (WHERE estado_modificacion = 'Publicado') AS published_rows,
                   count(*) FILTER (WHERE estado_modificacion = 'Cancelado') AS cancelled_rows
            FROM read_parquet('{parquet_path}')
            """
        ).fetchone()
    else:
        con.execute(f"COPY (SELECT 1 AS empty_placeholder WHERE false) TO '{parquet_path}' (FORMAT PARQUET);")
        stats = (0, 0, 0, 0)
    con.close()

    summary = {
        "recovered_at_utc": datetime.now(timezone.utc).isoformat(),
        "queried_goods_agreements": len(goods_ids),
        "failed_batches": failed_batches,
        "total_modification_rows": stats[0],
        "distinct_agreements_with_modifications": stats[1],
        "published_rows": stats[2],
        "cancelled_rows": stats[3],
    }
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
