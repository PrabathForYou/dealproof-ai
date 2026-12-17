"""DuckDB and Parquet storage utilities for DealProof AI."""

from dealproof.storage.duckdb_store import (
    fetch_dicts,
    open_duckdb_connection,
    write_models_parquet,
)
from dealproof.storage.pilot import build_secop2_pilot

__all__ = [
    "build_secop2_pilot",
    "fetch_dicts",
    "open_duckdb_connection",
    "write_models_parquet",
]
