"""DuckDB connection and Parquet I/O helpers."""

from __future__ import annotations

import pathlib
from collections.abc import Sequence

import duckdb
from pydantic import BaseModel


def open_duckdb_connection(memory_limit: str = "1GB", threads: int = 2) -> duckdb.DuckDBPyConnection:
    """Open an in-memory DuckDB connection with bounded memory and threads."""
    con = duckdb.connect()
    con.execute(f"PRAGMA memory_limit='{memory_limit}';")
    con.execute(f"PRAGMA threads={threads};")
    return con


def fetch_dicts(
    con: duckdb.DuckDBPyConnection,
    sql: str,
    params: Sequence[object] = (),
) -> list[dict[str, object]]:
    """Execute a DuckDB query and return rows as dictionaries."""
    cursor = con.execute(sql, list(params))
    cols = [desc[0] for desc in cursor.description]
    return [dict(zip(cols, row, strict=True)) for row in cursor.fetchall()]


def write_models_parquet(
    con: duckdb.DuckDBPyConnection,
    models: Sequence[BaseModel],
    parquet_path: pathlib.Path,
) -> None:
    """Serialize Pydantic models to a Parquet file via DuckDB."""
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    jsonl_path = parquet_path.with_suffix(".jsonl")
    with jsonl_path.open("w", encoding="utf-8") as fh:
        for item in models:
            fh.write(item.model_dump_json() + "\n")

    if models:
        con.execute(
            f"COPY (SELECT * FROM read_json_auto('{jsonl_path}', format='newline_delimited')) "
            f"TO '{parquet_path}' (FORMAT PARQUET);"
        )
    else:
        con.execute(
            f"COPY (SELECT 1 AS empty_placeholder WHERE false) TO '{parquet_path}' (FORMAT PARQUET);"
        )
    jsonl_path.unlink(missing_ok=True)
