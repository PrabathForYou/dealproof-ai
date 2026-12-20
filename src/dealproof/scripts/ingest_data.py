#!/usr/bin/env python3
"""Orchestrate streaming SECOP II CSV ingestion into normalized Parquet files.

Reads raw SECOP II exports (``contracts.csv``, ``execution.csv``,
``modifications.csv``) read-only from the directory specified by the
``DEALPROOF_DATA_DIR`` environment variable, projects only non-PII columns
required by the DealProof domain schemas, transforms rows with
``dealproof.adapters.secop2`` mappers, and writes normalized Parquet tables
(``agreements.parquet``, ``evidence.parquet``, ``amendments.parquet``) plus an
``ingestion_manifest.json`` report into ``data/processed/``.

Design safeguards:
- Raw CSV files are opened read-only and never modified.
- Streaming CSV reads + disk-backed SQLite snapshot deduplication + bounded
  DuckDB JSONL-to-Parquet conversion avoid loading multi-GB files into RAM.
- Malformed widths (e.g. SECOP II JSON 500 footers), CSV/UTF-8 parse errors,
  and per-row mapping/validation failures are explicitly counted and recorded
  with sanitized locators (never logging raw row contents or PII).
- Parquet outputs are written atomically via temporary files, with guaranteed
  cleanup on failure.
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import os
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import TextIO

import duckdb
from pydantic import BaseModel, ValidationError

from dealproof.adapters.secop2 import (
    map_contract_row,
    map_execution_row,
    map_modification_row,
)
from dealproof.preprocessing import compute_content_fingerprint
from dealproof.storage.duckdb_store import open_duckdb_connection

LOGGER = logging.getLogger("dealproof.ingest_data")

DATA_DIR_ENV_VAR = "DEALPROOF_DATA_DIR"
REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
DEFAULT_OUTPUT_DIR = REPO_ROOT / "data" / "processed"

DEFAULT_MEMORY_LIMIT = "1GB"
DEFAULT_THREADS = 2
DEFAULT_MAX_TEMP_SIZE = "16GB"
DEFAULT_BATCH_SIZE = 5_000
DEFAULT_MIN_FREE_GB = 0.5
MAX_ERROR_SAMPLES = 25
CSV_MAX_FIELD_SIZE = min(sys.maxsize, 16 * 1024 * 1024)

_SNAPSHOT_EXCLUDED_KEYS = frozenset({"Fecha Creacion", "row_locator"})

_SOURCE_REF_DUCKDB_TYPE = (
    "STRUCT("
    "dataset_id VARCHAR, "
    "source_locator VARCHAR, "
    "record_fingerprint VARCHAR, "
    "source_url VARCHAR"
    ")"
)

AGREEMENT_COLUMNS: dict[str, str] = {
    "agreement_id": "VARCHAR",
    "process_id": "VARCHAR",
    "contract_type": "VARCHAR",
    "status": "VARCHAR",
    "supplier_id": "VARCHAR",
    "buyer_id": "VARCHAR",
    "title_or_description": "VARCHAR",
    "delivery_conditions": "VARCHAR",
    "signed_at": "VARCHAR",
    "start_date": "VARCHAR",
    "end_date": "VARCHAR",
    "source_ref": _SOURCE_REF_DUCKDB_TYPE,
}

EVIDENCE_COLUMNS: dict[str, str] = {
    "evidence_id": "VARCHAR",
    "agreement_id": "VARCHAR",
    "item_id": "VARCHAR",
    "original_description": "VARCHAR",
    "event_type": "VARCHAR",
    "received_quantity": "VARCHAR",
    "planned_quantity": "VARCHAR",
    "awarded_quantity": "VARCHAR",
    "unit": "VARCHAR",
    "expected_date": "VARCHAR",
    "actual_date": "VARCHAR",
    "recorded_at": "VARCHAR",
    "available_at": "VARCHAR",
    "status": "VARCHAR",
    "snapshot_or_event_id": "VARCHAR",
    "is_cancelled": "BOOLEAN",
    "is_repeated_snapshot": "BOOLEAN",
    "evidence_validity": "VARCHAR",
    "source_ref": _SOURCE_REF_DUCKDB_TYPE,
}

AMENDMENT_COLUMNS: dict[str, str] = {
    "amendment_id": "VARCHAR",
    "agreement_id": "VARCHAR",
    "applicable_obligation_ids": "VARCHAR[]",
    "description": "VARCHAR",
    "amendment_type": "VARCHAR",
    "old_quantity": "VARCHAR",
    "new_quantity": "VARCHAR",
    "old_deadline": "VARCHAR",
    "new_deadline": "VARCHAR",
    "extended_days": "BIGINT",
    "effective_at": "VARCHAR",
    "available_at": "VARCHAR",
    "approved_at": "VARCHAR",
    "approval_status": "VARCHAR",
    "is_approved": "BOOLEAN",
    "is_cancelled": "BOOLEAN",
    "version": "VARCHAR",
    "scope_verified": "BOOLEAN",
    "source_ref": _SOURCE_REF_DUCKDB_TYPE,
}

# Non-PII column projections mapping raw SECOP II CSV export headers (or API
# snake_case headers) to the exact keys expected by dealproof.adapters.secop2.
CONTRACTS_COLUMN_ALIASES: dict[str, tuple[str, ...]] = {
    "id_contrato": ("id_contrato", "ID Contrato"),
    "proceso_de_compra": ("proceso_de_compra", "Proceso de Compra"),
    "tipo_de_contrato": ("tipo_de_contrato", "Tipo de Contrato"),
    "estado_contrato": ("estado_contrato", "Estado Contrato"),
    "objeto_del_contrato": ("objeto_del_contrato", "Objeto del Contrato"),
    "descripcion_del_proceso": (
        "descripcion_del_proceso",
        "Descripcion del Proceso",
        "Descripción del Proceso",
    ),
    "codigo_proveedor": ("codigo_proveedor", "Codigo Proveedor", "Código Proveedor"),
    "codigo_entidad": ("codigo_entidad", "Codigo Entidad", "Código Entidad"),
    "condiciones_de_entrega": ("condiciones_de_entrega", "Condiciones de Entrega"),
    "fecha_de_firma": ("fecha_de_firma", "Fecha de Firma"),
    "fecha_de_inicio_del_contrato": (
        "fecha_de_inicio_del_contrato",
        "Fecha de Inicio del Contrato",
    ),
    "fecha_de_fin_del_contrato": (
        "fecha_de_fin_del_contrato",
        "Fecha de Fin del Contrato",
    ),
    "urlproceso": ("urlproceso", "URLProceso"),
}

EXECUTION_COLUMN_ALIASES: dict[str, tuple[str, ...]] = {
    "Identificador del Contrato": (
        "Identificador del Contrato",
        "identificadorcontrato",
        "identificador_del_contrato",
    ),
    "Tipo de Ejecucion": (
        "Tipo de Ejecucion",
        "Tipo de Ejecución",
        "tipoejecucion",
        "tipo_de_ejecucion",
    ),
    "Nombre del Plan": ("Nombre del Plan", "nombre_del_plan"),
    "Fecha de Entrega Esperada": (
        "Fecha de Entrega Esperada",
        "fechadeentregaesperada",
        "fecha_de_entrega_esperada",
    ),
    "Porcentaje de Avance Esperado": (
        "Porcentaje de Avance Esperado",
        "porcentaje_de_avance_esperado",
    ),
    "Fecha de Entrega Real": (
        "Fecha de Entrega Real",
        "fechadeentregareal",
        "fecha_de_entrega_real",
    ),
    "Porcentaje de avance real": (
        "Porcentaje de avance real",
        "Porcentaje de Avance Real",
        "porcentaje_de_avance_real",
    ),
    "Estado del contrato": (
        "Estado del contrato",
        "Estado del Contrato",
        "estado_del_contrato",
    ),
    "Referencia de articulos": (
        "Referencia de articulos",
        "Referencia de artículos",
        "referencia_de_articulos",
    ),
    "Descripción": ("Descripción", "Descripcion", "descripci_n", "descripcion"),
    "Unidad": ("Unidad", "unidad"),
    "Cantidad adjudicada": (
        "Cantidad adjudicada",
        "Cantidad Adjudicada",
        "cantidad_adjudicada",
    ),
    "Cantidad planeada": (
        "Cantidad planeada",
        "Cantidad Planeada",
        "cantidad_planeada",
    ),
    "Cantidad Recibida": (
        "Cantidad Recibida",
        "Cantidad recibida",
        "cantidadrecibida",
        "cantidad_recibida",
    ),
    "Cantidad por Recibir": (
        "Cantidad por Recibir",
        "Cantidad por recibir",
        "cantidadporrecibir",
        "cantidad_por_recibir",
    ),
    "Fecha Creacion": (
        "Fecha Creacion",
        "Fecha Creación",
        "fechacreacion",
        "fecha_creacion",
    ),
}

MODIFICATIONS_COLUMN_ALIASES: dict[str, tuple[str, ...]] = {
    "ID Contrato": ("ID Contrato", "id_contrato"),
    "Identificador modificacion": (
        "Identificador modificacion",
        "Identificador modificación",
        "identificador_modificacion",
    ),
    "Numero version": ("Numero version", "Número versión", "numero_version"),
    "Estado modificacion": (
        "Estado modificacion",
        "Estado modificación",
        "estado_modificacion",
    ),
    "Dias extendidos": ("Dias extendidos", "Días extendidos", "dias_extendidos"),
    "Descripcion": ("Descripcion", "Descripción", "descripcion"),
    "Proposito modificacion": (
        "Proposito modificacion",
        "Propósito modificación",
        "proposito_modificacion",
    ),
    "Fecha fin entrega": ("Fecha fin entrega", "fecha_fin_entrega"),
    "fecha_fin_contrato": ("fecha_fin_contrato",),
    "Fecha inicio entrega": ("Fecha inicio entrega", "fecha_inicio_entrega"),
    "fecha_inicio_contrato": ("fecha_inicio_contrato",),
    "Fecha de aprobacion": (
        "Fecha de aprobacion",
        "Fecha de aprobación",
        "fecha_de_aprobacion",
    ),
}


class IngestionError(RuntimeError):
    """Base error for unrecoverable ingestion failures."""


class IngestionConfigError(IngestionError):
    """Raised when required environment variables, paths, or disk checks fail."""


class HeaderValidationError(IngestionError):
    """Raised when a raw CSV header is missing, duplicated, or incompatible."""


@dataclass
class DatasetIngestionStats:
    """Structured, PII-free accounting for a single dataset ingestion."""

    dataset: str
    input_path: str
    output_path: str
    status: str = "pending"
    source_bytes: int | None = None
    source_unchanged: bool | None = None
    header_count: int = 0
    selected_columns: list[str] = field(default_factory=list)
    rows_read: int = 0
    rows_written: int = 0
    repeated_snapshot_rows: int = 0
    cancelled_rows: int = 0
    malformed_width_rows: int = 0
    mapping_error_rows: int = 0
    validation_error_rows: int = 0
    csv_parse_errors: int = 0
    error_samples: list[dict[str, object]] = field(default_factory=list)
    fatal_error: str | None = None
    elapsed_seconds: float = 0.0

    @property
    def total_rejected_rows(self) -> int:
        return (
            self.malformed_width_rows
            + self.mapping_error_rows
            + self.validation_error_rows
            + self.csv_parse_errors
        )

    def record_error_sample(self, sample: dict[str, object]) -> None:
        if len(self.error_samples) < MAX_ERROR_SAMPLES:
            self.error_samples.append(sample)

    def to_dict(self) -> dict[str, object]:
        return {
            "dataset": self.dataset,
            "input_path": self.input_path,
            "output_path": self.output_path,
            "status": self.status,
            "source_bytes": self.source_bytes,
            "source_unchanged": self.source_unchanged,
            "header_count": self.header_count,
            "selected_columns": self.selected_columns,
            "rows_read": self.rows_read,
            "rows_written": self.rows_written,
            "repeated_snapshot_rows": self.repeated_snapshot_rows,
            "cancelled_rows": self.cancelled_rows,
            "malformed_width_rows": self.malformed_width_rows,
            "mapping_error_rows": self.mapping_error_rows,
            "validation_error_rows": self.validation_error_rows,
            "csv_parse_errors": self.csv_parse_errors,
            "total_rejected_rows": self.total_rejected_rows,
            "error_samples": self.error_samples,
            "fatal_error": self.fatal_error,
            "elapsed_seconds": round(self.elapsed_seconds, 3),
        }


def _sql_quote(value: str) -> str:
    """Safely single-quote a SQL string literal for DuckDB."""
    return "'" + value.replace("'", "''") + "'"


def _compute_receipt_fingerprint_bytes(row: Mapping[str, object]) -> bytes:
    """Compute the exact 32-byte SHA-256 content digest used by secop2.py."""
    content = {
        k: (str(v).strip() if v is not None else None)
        for k, v in row.items()
        if k not in _SNAPSHOT_EXCLUDED_KEYS
    }
    return bytes.fromhex(compute_content_fingerprint(content))


class SnapshotDeduplicator:
    """Disk-backed exact SHA-256 snapshot tracker with bounded RAM usage.

    Matches ``dealproof.adapters.secop2.detect_repeated_snapshots`` semantics
    (excluding ``Fecha Creacion`` and ``row_locator``) without holding all
    execution rows in memory.
    """

    _SQLITE_CHUNK_SIZE = 900

    def __init__(self, temp_dir: pathlib.Path) -> None:
        self._db_path = temp_dir / "execution_snapshots.sqlite3"
        self._conn: sqlite3.Connection | None = None

    def __enter__(self) -> SnapshotDeduplicator:
        self._conn = sqlite3.connect(str(self._db_path))
        self._conn.execute("PRAGMA journal_mode = OFF;")
        self._conn.execute("PRAGMA synchronous = OFF;")
        self._conn.execute("PRAGMA temp_store = FILE;")
        self._conn.execute("PRAGMA cache_size = -16000;")
        self._conn.execute(
            "CREATE TABLE seen_snapshots (fp BLOB PRIMARY KEY) WITHOUT ROWID;"
        )
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        if self._conn is not None:
            try:
                self._conn.close()
            finally:
                self._conn = None
        self._db_path.unlink(missing_ok=True)

    def check_and_mark_batch(self, rows: Sequence[Mapping[str, object]]) -> list[bool]:
        """Return a repeated-snapshot boolean per row and record unseen digests."""
        if self._conn is None:
            raise RuntimeError("SnapshotDeduplicator must be used as a context manager.")
        if not rows:
            return []

        flags = [False] * len(rows)
        batch_seen: set[bytes] = set()
        first_seen_indices: dict[bytes, int] = {}

        for idx, row in enumerate(rows):
            fp = _compute_receipt_fingerprint_bytes(row)
            if fp in batch_seen:
                flags[idx] = True
            else:
                batch_seen.add(fp)
                first_seen_indices[fp] = idx

        candidates = list(first_seen_indices.keys())
        db_hits: set[bytes] = set()
        cur = self._conn.cursor()

        for offset in range(0, len(candidates), self._SQLITE_CHUNK_SIZE):
            chunk = candidates[offset : offset + self._SQLITE_CHUNK_SIZE]
            placeholders = ",".join("?" for _ in chunk)
            cur.execute(
                f"SELECT fp FROM seen_snapshots WHERE fp IN ({placeholders})",
                chunk,
            )
            for (hit_fp,) in cur.fetchall():
                db_hits.add(hit_fp)

        new_fps: list[tuple[bytes]] = []
        for fp, idx in first_seen_indices.items():
            if fp in db_hits:
                flags[idx] = True
            else:
                new_fps.append((fp,))

        if new_fps:
            with self._conn:
                self._conn.executemany(
                    "INSERT OR IGNORE INTO seen_snapshots (fp) VALUES (?)",
                    new_fps,
                )

        return flags


def resolve_data_dir(data_dir_override: pathlib.Path | None = None) -> pathlib.Path:
    """Resolve and validate the raw SECOP II dataset directory."""
    if data_dir_override is not None:
        raw_path = data_dir_override
    else:
        env_val = os.environ.get(DATA_DIR_ENV_VAR, "").strip()
        if not env_val:
            raise IngestionConfigError(
                f"Environment variable {DATA_DIR_ENV_VAR} is not set or empty. "
                f"Export {DATA_DIR_ENV_VAR} pointing to the raw SECOP II CSV directory "
                "or pass --data-dir."
            )
        raw_path = pathlib.Path(env_val)

    resolved = raw_path.expanduser().resolve()
    if not resolved.exists():
        raise IngestionConfigError(f"Data directory does not exist: {resolved}")
    if not resolved.is_dir():
        raise IngestionConfigError(f"Data path is not a directory: {resolved}")
    if not os.access(resolved, os.R_OK | os.X_OK):
        raise IngestionConfigError(f"Data directory is not readable: {resolved}")
    return resolved


def check_disk_space(target_dir: pathlib.Path, min_free_gb: float) -> float:
    """Verify minimum free disk space on the filesystem backing ``target_dir``."""
    target_dir.mkdir(parents=True, exist_ok=True)
    usage = shutil.disk_usage(target_dir)
    free_gb = usage.free / (1024**3)
    if free_gb < min_free_gb:
        raise IngestionConfigError(
            f"Insufficient free disk space in {target_dir}: "
            f"{free_gb:.2f} GiB free, require at least {min_free_gb:.2f} GiB."
        )
    return free_gb


def build_header_projection(
    headers: Sequence[str],
    alias_map: Mapping[str, tuple[str, ...]],
    required_keys: frozenset[str],
    dataset_name: str,
) -> list[tuple[int, str]]:
    """Validate CSV headers and return ``(column_index, canonical_key)`` pairs."""
    if not headers:
        raise HeaderValidationError(f"{dataset_name}: CSV header row is empty.")

    cleaned_headers = [h.strip() for h in headers]
    if len(cleaned_headers) != len(set(cleaned_headers)):
        seen: set[str] = set()
        dupes = sorted({h for h in cleaned_headers if h in seen or seen.add(h)})
        raise HeaderValidationError(
            f"{dataset_name}: duplicate CSV header names detected: {dupes}"
        )

    header_index = {name: idx for idx, name in enumerate(cleaned_headers)}
    projection: list[tuple[int, str]] = []
    matched_keys: set[str] = set()

    for canonical_key, aliases in alias_map.items():
        for alias in aliases:
            if alias in header_index:
                projection.append((header_index[alias], canonical_key))
                matched_keys.add(canonical_key)
                break

    missing_required = sorted(required_keys - matched_keys)
    if missing_required:
        expected_aliases = {k: list(alias_map[k]) for k in missing_required}
        raise HeaderValidationError(
            f"{dataset_name}: missing required key column(s) {missing_required}. "
            f"Accepted header aliases: {expected_aliases}."
        )

    return projection


def _configure_duckdb_connection(
    temp_dir: pathlib.Path,
    memory_limit: str,
    threads: int,
    max_temp_size: str,
) -> duckdb.DuckDBPyConnection:
    """Open a memory-bounded DuckDB connection configured for safe disk spill."""
    con = open_duckdb_connection(memory_limit=memory_limit, threads=threads)
    duckdb_tmp = temp_dir / "duckdb_spill"
    duckdb_tmp.mkdir(parents=True, exist_ok=True)
    con.execute("SET preserve_insertion_order = false;")
    con.execute(f"SET max_temp_directory_size = {_sql_quote(max_temp_size)};")
    con.execute("SET temp_directory = ?;", [str(duckdb_tmp)])
    return con


def _write_jsonl_to_parquet_atomic(
    con: duckdb.DuckDBPyConnection,
    jsonl_path: pathlib.Path,
    parquet_path: pathlib.Path,
    columns: Mapping[str, str],
    row_count: int,
) -> None:
    """Convert a newline-delimited JSON file to Parquet via DuckDB atomically."""
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_parquet = parquet_path.with_name(f".{parquet_path.name}.tmp")
    try:
        if row_count == 0:
            select_exprs = ", ".join(
                f'CAST(NULL AS {col_type}) AS "{col_name}"'
                for col_name, col_type in columns.items()
            )
            con.execute(
                f"COPY (SELECT {select_exprs} WHERE FALSE) "
                f"TO {_sql_quote(str(tmp_parquet))} (FORMAT PARQUET, COMPRESSION ZSTD);"
            )
        else:
            col_spec = ", ".join(
                f"{_sql_quote(col_name)}: {_sql_quote(col_type)}"
                for col_name, col_type in columns.items()
            )
            con.execute(
                "COPY ("
                f"SELECT * FROM read_json("
                f"{_sql_quote(str(jsonl_path))}, "
                "format = 'newline_delimited', "
                f"columns = {{{col_spec}}}"
                ")"
                f") TO {_sql_quote(str(tmp_parquet))} "
                "(FORMAT PARQUET, COMPRESSION ZSTD);"
            )
        os.replace(tmp_parquet, parquet_path)
    except Exception:
        tmp_parquet.unlink(missing_ok=True)
        raise


def _check_error_budget(
    stats: DatasetIngestionStats,
    max_row_errors: int | None,
    strict: bool,
) -> None:
    """Enforce optional strict mode or maximum per-dataset error threshold."""
    if strict and stats.total_rejected_rows > 0:
        raise IngestionError(
            f"{stats.dataset}: strict mode aborted on first rejected row "
            f"(rejected={stats.total_rejected_rows})."
        )
    if max_row_errors is not None and stats.total_rejected_rows > max_row_errors:
        raise IngestionError(
            f"{stats.dataset}: rejected rows ({stats.total_rejected_rows}) "
            f"exceeded --max-row-errors={max_row_errors}."
        )


def _ingest_simple_csv(
    *,
    dataset_name: str,
    csv_path: pathlib.Path,
    parquet_path: pathlib.Path,
    alias_map: Mapping[str, tuple[str, ...]],
    required_keys: frozenset[str],
    row_mapper: Callable[[Mapping[str, object], str], BaseModel],
    parquet_columns: Mapping[str, str],
    con: duckdb.DuckDBPyConnection,
    temp_dir: pathlib.Path,
    locator_prefix: str,
    max_row_errors: int | None,
    strict: bool,
) -> DatasetIngestionStats:
    """Stream-ingest a CSV through a pure row mapper and write a Parquet file."""
    started = time.monotonic()
    stats = DatasetIngestionStats(
        dataset=dataset_name,
        input_path=str(csv_path),
        output_path=str(parquet_path),
    )

    if not csv_path.exists():
        stats.status = "failed"
        stats.fatal_error = f"Source CSV file not found: {csv_path}"
        stats.elapsed_seconds = time.monotonic() - started
        raise FileNotFoundError(stats.fatal_error)
    if not csv_path.is_file():
        stats.status = "failed"
        stats.fatal_error = f"Source CSV path is not a regular file: {csv_path}"
        stats.elapsed_seconds = time.monotonic() - started
        raise IngestionConfigError(stats.fatal_error)

    before_stat = csv_path.stat()
    stats.source_bytes = before_stat.st_size
    jsonl_path = temp_dir / f"{dataset_name}.jsonl"

    try:
        with (
            csv_path.open("r", encoding="utf-8-sig", newline="") as in_fh,
            jsonl_path.open("w", encoding="utf-8") as out_fh,
        ):
            reader = csv.reader(in_fh, strict=True)
            try:
                headers = next(reader)
            except StopIteration as exc:
                raise HeaderValidationError(
                    f"{dataset_name}: CSV file is empty (no header row): {csv_path}"
                ) from exc
            except (csv.Error, UnicodeDecodeError) as exc:
                raise HeaderValidationError(
                    f"{dataset_name}: failed to parse CSV header ({type(exc).__name__}): {exc}"
                ) from exc

            expected_width = len(headers)
            stats.header_count = expected_width
            projection = build_header_projection(
                headers=headers,
                alias_map=alias_map,
                required_keys=required_keys,
                dataset_name=dataset_name,
            )
            stats.selected_columns = [col_name for _, col_name in projection]

            logical_row = 0
            try:
                for logical_row, raw_row in enumerate(reader, start=1):
                    stats.rows_read += 1
                    if len(raw_row) != expected_width:
                        stats.malformed_width_rows += 1
                        stats.record_error_sample(
                            {
                                "reason": "malformed_width",
                                "logical_row": logical_row,
                                "physical_line": reader.line_num,
                                "expected_fields": expected_width,
                                "actual_fields": len(raw_row),
                            }
                        )
                        _check_error_budget(stats, max_row_errors, strict)
                        continue

                    projected = {key: raw_row[idx] for idx, key in projection}
                    locator = f"{locator_prefix}:row:{logical_row}"
                    try:
                        model = row_mapper(projected, locator)
                    except ValidationError as exc:
                        stats.validation_error_rows += 1
                        stats.record_error_sample(
                            {
                                "reason": "validation_error",
                                "logical_row": logical_row,
                                "locator": locator,
                                "error_count": exc.error_count(),
                                "error_types": sorted(
                                    {err["type"] for err in exc.errors()}
                                ),
                            }
                        )
                        _check_error_budget(stats, max_row_errors, strict)
                        continue
                    except ValueError as exc:
                        stats.mapping_error_rows += 1
                        stats.record_error_sample(
                            {
                                "reason": "mapping_error",
                                "logical_row": logical_row,
                                "locator": locator,
                                "error_class": type(exc).__name__,
                            }
                        )
                        _check_error_budget(stats, max_row_errors, strict)
                        continue

                    if getattr(model, "is_cancelled", False):
                        stats.cancelled_rows += 1

                    out_fh.write(model.model_dump_json() + "\n")
                    stats.rows_written += 1

                    if stats.rows_read % 250_000 == 0:
                        LOGGER.info(
                            "%s: processed %d rows (%d written, %d rejected)",
                            dataset_name,
                            stats.rows_read,
                            stats.rows_written,
                            stats.total_rejected_rows,
                        )
            except (csv.Error, UnicodeDecodeError) as exc:
                stats.csv_parse_errors += 1
                stats.record_error_sample(
                    {
                        "reason": "csv_parse_error",
                        "after_logical_row": logical_row,
                        "physical_line": reader.line_num,
                        "error_class": type(exc).__name__,
                    }
                )
                LOGGER.warning(
                    "%s: terminated CSV stream after logical row %d due to %s",
                    dataset_name,
                    logical_row,
                    type(exc).__name__,
                )
                _check_error_budget(stats, max_row_errors, strict)

        if stats.rows_read > 0 and stats.rows_written == 0:
            raise IngestionError(
                f"{dataset_name}: 0 of {stats.rows_read} rows passed validation "
                f"(malformed_width={stats.malformed_width_rows}, "
                f"mapping_errors={stats.mapping_error_rows}, "
                f"validation_errors={stats.validation_error_rows}, "
                f"csv_parse_errors={stats.csv_parse_errors})."
            )

        _write_jsonl_to_parquet_atomic(
            con=con,
            jsonl_path=jsonl_path,
            parquet_path=parquet_path,
            columns=parquet_columns,
            row_count=stats.rows_written,
        )

        after_stat = csv_path.stat()
        stats.source_unchanged = (
            before_stat.st_size == after_stat.st_size
            and before_stat.st_mtime_ns == after_stat.st_mtime_ns
        )
        if not stats.source_unchanged:
            LOGGER.warning(
                "%s: source file size or mtime changed externally during read.",
                dataset_name,
            )

        stats.status = "succeeded"
        return stats
    except Exception as exc:
        stats.status = "failed"
        stats.fatal_error = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        jsonl_path.unlink(missing_ok=True)
        stats.elapsed_seconds = time.monotonic() - started


def ingest_contracts(
    csv_path: pathlib.Path,
    out_dir: pathlib.Path,
    con: duckdb.DuckDBPyConnection,
    temp_dir: pathlib.Path,
    *,
    max_row_errors: int | None = None,
    strict: bool = False,
) -> DatasetIngestionStats:
    """Ingest raw SECOP II ``contracts.csv`` into ``agreements.parquet``."""
    return _ingest_simple_csv(
        dataset_name="contracts",
        csv_path=csv_path,
        parquet_path=out_dir / "agreements.parquet",
        alias_map=CONTRACTS_COLUMN_ALIASES,
        required_keys=frozenset({"id_contrato"}),
        row_mapper=map_contract_row,
        parquet_columns=AGREEMENT_COLUMNS,
        con=con,
        temp_dir=temp_dir,
        locator_prefix="contracts_csv",
        max_row_errors=max_row_errors,
        strict=strict,
    )


def ingest_modifications(
    csv_path: pathlib.Path,
    out_dir: pathlib.Path,
    con: duckdb.DuckDBPyConnection,
    temp_dir: pathlib.Path,
    *,
    max_row_errors: int | None = None,
    strict: bool = False,
) -> DatasetIngestionStats:
    """Ingest raw SECOP II ``modifications.csv`` into ``amendments.parquet``."""
    return _ingest_simple_csv(
        dataset_name="modifications",
        csv_path=csv_path,
        parquet_path=out_dir / "amendments.parquet",
        alias_map=MODIFICATIONS_COLUMN_ALIASES,
        required_keys=frozenset({"ID Contrato"}),
        row_mapper=map_modification_row,
        parquet_columns=AMENDMENT_COLUMNS,
        con=con,
        temp_dir=temp_dir,
        locator_prefix="modifications_csv",
        max_row_errors=max_row_errors,
        strict=strict,
    )


def ingest_execution(
    csv_path: pathlib.Path,
    out_dir: pathlib.Path,
    con: duckdb.DuckDBPyConnection,
    temp_dir: pathlib.Path,
    *,
    batch_size: int = DEFAULT_BATCH_SIZE,
    max_row_errors: int | None = None,
    strict: bool = False,
) -> DatasetIngestionStats:
    """Ingest raw SECOP II ``execution.csv`` into ``evidence.parquet``.

    Uses bounded-memory batched snapshot deduplication so ``is_repeated_snapshot``
    matches ``detect_repeated_snapshots`` without loading the full CSV into RAM.
    """
    started = time.monotonic()
    parquet_path = out_dir / "evidence.parquet"
    stats = DatasetIngestionStats(
        dataset="execution",
        input_path=str(csv_path),
        output_path=str(parquet_path),
    )

    if not csv_path.exists():
        stats.status = "failed"
        stats.fatal_error = f"Source CSV file not found: {csv_path}"
        stats.elapsed_seconds = time.monotonic() - started
        raise FileNotFoundError(stats.fatal_error)
    if not csv_path.is_file():
        stats.status = "failed"
        stats.fatal_error = f"Source CSV path is not a regular file: {csv_path}"
        stats.elapsed_seconds = time.monotonic() - started
        raise IngestionConfigError(stats.fatal_error)

    before_stat = csv_path.stat()
    stats.source_bytes = before_stat.st_size
    jsonl_path = temp_dir / "execution.jsonl"

    def _flush_batch(
        batch: list[tuple[int, dict[str, object]]],
        dedup: SnapshotDeduplicator,
        out_fh: TextIO,
    ) -> None:
        if not batch:
            return
        rows_only = [row_dict for _, row_dict in batch]
        repeated_flags = dedup.check_and_mark_batch(rows_only)
        for (logical_row, projected), is_repeated in zip(
            batch, repeated_flags, strict=True
        ):
            locator = f"execution_csv:row:{logical_row}"
            try:
                evidence = map_execution_row(
                    projected,
                    locator,
                    is_repeated_snapshot=is_repeated,
                )
            except ValidationError as exc:
                stats.validation_error_rows += 1
                stats.record_error_sample(
                    {
                        "reason": "validation_error",
                        "logical_row": logical_row,
                        "locator": locator,
                        "error_count": exc.error_count(),
                        "error_types": sorted({err["type"] for err in exc.errors()}),
                    }
                )
                _check_error_budget(stats, max_row_errors, strict)
                continue
            except ValueError as exc:
                stats.mapping_error_rows += 1
                stats.record_error_sample(
                    {
                        "reason": "mapping_error",
                        "logical_row": logical_row,
                        "locator": locator,
                        "error_class": type(exc).__name__,
                    }
                )
                _check_error_budget(stats, max_row_errors, strict)
                continue

            if evidence.is_repeated_snapshot:
                stats.repeated_snapshot_rows += 1
            if evidence.is_cancelled:
                stats.cancelled_rows += 1

            out_fh.write(evidence.model_dump_json() + "\n")
            stats.rows_written += 1

    try:
        with (
            csv_path.open("r", encoding="utf-8-sig", newline="") as in_fh,
            jsonl_path.open("w", encoding="utf-8") as out_fh,
            SnapshotDeduplicator(temp_dir) as dedup,
        ):
            reader = csv.reader(in_fh, strict=True)
            try:
                headers = next(reader)
            except StopIteration as exc:
                raise HeaderValidationError(
                    f"execution: CSV file is empty (no header row): {csv_path}"
                ) from exc
            except (csv.Error, UnicodeDecodeError) as exc:
                raise HeaderValidationError(
                    f"execution: failed to parse CSV header ({type(exc).__name__}): {exc}"
                ) from exc

            expected_width = len(headers)
            stats.header_count = expected_width
            projection = build_header_projection(
                headers=headers,
                alias_map=EXECUTION_COLUMN_ALIASES,
                required_keys=frozenset({"Identificador del Contrato"}),
                dataset_name="execution",
            )
            stats.selected_columns = [col_name for _, col_name in projection]

            batch: list[tuple[int, dict[str, object]]] = []
            logical_row = 0
            try:
                for logical_row, raw_row in enumerate(reader, start=1):
                    stats.rows_read += 1
                    if len(raw_row) != expected_width:
                        stats.malformed_width_rows += 1
                        stats.record_error_sample(
                            {
                                "reason": "malformed_width",
                                "logical_row": logical_row,
                                "physical_line": reader.line_num,
                                "expected_fields": expected_width,
                                "actual_fields": len(raw_row),
                            }
                        )
                        _check_error_budget(stats, max_row_errors, strict)
                        continue

                    projected: dict[str, object] = {
                        key: raw_row[idx] for idx, key in projection
                    }
                    batch.append((logical_row, projected))

                    if len(batch) >= batch_size:
                        _flush_batch(batch, dedup, out_fh)
                        batch.clear()

                    if stats.rows_read % 250_000 == 0:
                        LOGGER.info(
                            "execution: processed %d rows (%d written, %d repeated, %d rejected)",
                            stats.rows_read,
                            stats.rows_written,
                            stats.repeated_snapshot_rows,
                            stats.total_rejected_rows,
                        )
            except (csv.Error, UnicodeDecodeError) as exc:
                stats.csv_parse_errors += 1
                stats.record_error_sample(
                    {
                        "reason": "csv_parse_error",
                        "after_logical_row": logical_row,
                        "physical_line": reader.line_num,
                        "error_class": type(exc).__name__,
                    }
                )
                LOGGER.warning(
                    "execution: terminated CSV stream after logical row %d due to %s",
                    logical_row,
                    type(exc).__name__,
                )
                _check_error_budget(stats, max_row_errors, strict)

            if batch:
                _flush_batch(batch, dedup, out_fh)
                batch.clear()

        if stats.rows_read > 0 and stats.rows_written == 0:
            raise IngestionError(
                f"execution: 0 of {stats.rows_read} rows passed validation "
                f"(malformed_width={stats.malformed_width_rows}, "
                f"mapping_errors={stats.mapping_error_rows}, "
                f"validation_errors={stats.validation_error_rows}, "
                f"csv_parse_errors={stats.csv_parse_errors})."
            )

        _write_jsonl_to_parquet_atomic(
            con=con,
            jsonl_path=jsonl_path,
            parquet_path=parquet_path,
            columns=EVIDENCE_COLUMNS,
            row_count=stats.rows_written,
        )

        after_stat = csv_path.stat()
        stats.source_unchanged = (
            before_stat.st_size == after_stat.st_size
            and before_stat.st_mtime_ns == after_stat.st_mtime_ns
        )
        if not stats.source_unchanged:
            LOGGER.warning(
                "execution: source file size or mtime changed externally during read."
            )

        stats.status = "succeeded"
        return stats
    except Exception as exc:
        stats.status = "failed"
        stats.fatal_error = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        jsonl_path.unlink(missing_ok=True)
        stats.elapsed_seconds = time.monotonic() - started


def orchestrate_ingestion(
    *,
    data_dir: pathlib.Path,
    out_dir: pathlib.Path = DEFAULT_OUTPUT_DIR,
    memory_limit: str = DEFAULT_MEMORY_LIMIT,
    threads: int = DEFAULT_THREADS,
    max_temp_size: str = DEFAULT_MAX_TEMP_SIZE,
    batch_size: int = DEFAULT_BATCH_SIZE,
    min_free_gb: float = DEFAULT_MIN_FREE_GB,
    max_row_errors: int | None = None,
    strict: bool = False,
    fail_fast: bool = False,
) -> dict[str, object]:
    """Run the full SECOP II ingestion pipeline and persist an audit manifest."""
    if batch_size <= 0:
        raise IngestionConfigError("--batch-size must be a positive integer.")
    if threads <= 0:
        raise IngestionConfigError("--threads must be a positive integer.")

    free_gb = check_disk_space(out_dir, min_free_gb=min_free_gb)
    csv.field_size_limit(CSV_MAX_FIELD_SIZE)

    started_utc = datetime.now(timezone.utc).isoformat()
    pipeline_start = time.monotonic()

    manifest: dict[str, object] = {
        "started_at_utc": started_utc,
        "completed_at_utc": None,
        "data_dir": str(data_dir),
        "output_dir": str(out_dir),
        "duckdb_version": duckdb.__version__,
        "memory_limit": memory_limit,
        "threads": threads,
        "free_disk_gb_at_start": round(free_gb, 3),
        "strict": strict,
        "max_row_errors": max_row_errors,
        "datasets": {},
        "overall_status": "in_progress",
    }

    jobs: list[tuple[str, pathlib.Path, pathlib.Path, Callable[[duckdb.DuckDBPyConnection, pathlib.Path], DatasetIngestionStats]]] = [
        (
            "contracts",
            data_dir / "contracts.csv",
            out_dir / "agreements.parquet",
            lambda con, tmp: ingest_contracts(
                csv_path=data_dir / "contracts.csv",
                out_dir=out_dir,
                con=con,
                temp_dir=tmp,
                max_row_errors=max_row_errors,
                strict=strict,
            ),
        ),
        (
            "execution",
            data_dir / "execution.csv",
            out_dir / "evidence.parquet",
            lambda con, tmp: ingest_execution(
                csv_path=data_dir / "execution.csv",
                out_dir=out_dir,
                con=con,
                temp_dir=tmp,
                batch_size=batch_size,
                max_row_errors=max_row_errors,
                strict=strict,
            ),
        ),
        (
            "modifications",
            data_dir / "modifications.csv",
            out_dir / "amendments.parquet",
            lambda con, tmp: ingest_modifications(
                csv_path=data_dir / "modifications.csv",
                out_dir=out_dir,
                con=con,
                temp_dir=tmp,
                max_row_errors=max_row_errors,
                strict=strict,
            ),
        ),
    ]

    datasets_report: dict[str, object] = {}
    any_failed = False

    with tempfile.TemporaryDirectory(prefix=".ingest_tmp_", dir=out_dir) as tmp_str:
        temp_dir = pathlib.Path(tmp_str)
        con = _configure_duckdb_connection(
            temp_dir=temp_dir,
            memory_limit=memory_limit,
            threads=threads,
            max_temp_size=max_temp_size,
        )
        try:
            for name, input_path, output_path, runner in jobs:
                LOGGER.info("Starting ingestion for %s (%s -> %s)", name, input_path, output_path)
                try:
                    stats = runner(con, temp_dir)
                    datasets_report[name] = stats.to_dict()
                    LOGGER.info(
                        "Finished %s: rows_read=%d rows_written=%d rejected=%d elapsed=%.2fs",
                        name,
                        stats.rows_read,
                        stats.rows_written,
                        stats.total_rejected_rows,
                        stats.elapsed_seconds,
                    )
                except (
                    IngestionError,
                    FileNotFoundError,
                    PermissionError,
                    OSError,
                    duckdb.Error,
                    sqlite3.Error,
                ) as exc:
                    any_failed = True
                    LOGGER.error(
                        "Ingestion failed for %s (%s): %s",
                        name,
                        type(exc).__name__,
                        exc,
                    )
                    datasets_report[name] = {
                        "dataset": name,
                        "input_path": str(input_path),
                        "output_path": str(output_path),
                        "status": "failed",
                        "fatal_error": f"{type(exc).__name__}: {exc}",
                    }
                    if fail_fast:
                        break
        finally:
            con.close()

    manifest["datasets"] = datasets_report
    manifest["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
    manifest["elapsed_seconds"] = round(time.monotonic() - pipeline_start, 3)
    manifest["overall_status"] = "failed" if any_failed else "succeeded"

    manifest_path = out_dir / "ingestion_manifest.json"
    tmp_manifest = out_dir / ".ingestion_manifest.json.tmp"
    try:
        tmp_manifest.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        os.replace(tmp_manifest, manifest_path)
    except OSError as exc:
        tmp_manifest.unlink(missing_ok=True)
        LOGGER.error("Failed to write ingestion manifest %s: %s", manifest_path, exc)
        manifest["overall_status"] = "failed"

    return manifest


def build_arg_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser for SECOP II data ingestion."""
    parser = argparse.ArgumentParser(
        description=(
            "Ingest raw SECOP II CSV exports (contracts.csv, execution.csv, "
            "modifications.csv) into normalized DealProof Parquet files."
        )
    )
    parser.add_argument(
        "--data-dir",
        type=pathlib.Path,
        default=None,
        help=(
            f"Override raw CSV directory (defaults to ${DATA_DIR_ENV_VAR})."
        ),
    )
    parser.add_argument(
        "--out-dir",
        type=pathlib.Path,
        default=DEFAULT_OUTPUT_DIR,
        help=f"Output directory for Parquet files (default: {DEFAULT_OUTPUT_DIR}).",
    )
    parser.add_argument(
        "--memory-limit",
        type=str,
        default=DEFAULT_MEMORY_LIMIT,
        help=f"DuckDB memory limit (default: {DEFAULT_MEMORY_LIMIT}).",
    )
    parser.add_argument(
        "--threads",
        type=int,
        default=DEFAULT_THREADS,
        help=f"DuckDB worker threads (default: {DEFAULT_THREADS}).",
    )
    parser.add_argument(
        "--max-temp-size",
        type=str,
        default=DEFAULT_MAX_TEMP_SIZE,
        help=f"DuckDB maximum spill directory size (default: {DEFAULT_MAX_TEMP_SIZE}).",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=DEFAULT_BATCH_SIZE,
        help=f"Batch size for execution snapshot deduplication (default: {DEFAULT_BATCH_SIZE}).",
    )
    parser.add_argument(
        "--min-free-gb",
        type=float,
        default=DEFAULT_MIN_FREE_GB,
        help=f"Minimum free disk space in GiB required before starting (default: {DEFAULT_MIN_FREE_GB}).",
    )
    parser.add_argument(
        "--max-row-errors",
        type=int,
        default=None,
        help="Optional hard cap on rejected rows per dataset before aborting that dataset.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Abort a dataset immediately on the first malformed, unmappable, or invalid row.",
    )
    parser.add_argument(
        "--fail-fast",
        action="store_true",
        help="Stop the pipeline immediately if any dataset fails instead of continuing remaining datasets.",
    )
    parser.add_argument(
        "--log-level",
        choices=("DEBUG", "INFO", "WARNING", "ERROR"),
        default="INFO",
        help="Logging verbosity (default: INFO).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint returning process exit status."""
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    try:
        data_dir = resolve_data_dir(args.data_dir)
        out_dir = args.out_dir.expanduser().resolve()
        manifest = orchestrate_ingestion(
            data_dir=data_dir,
            out_dir=out_dir,
            memory_limit=args.memory_limit,
            threads=args.threads,
            max_temp_size=args.max_temp_size,
            batch_size=args.batch_size,
            min_free_gb=args.min_free_gb,
            max_row_errors=args.max_row_errors,
            strict=args.strict,
            fail_fast=args.fail_fast,
        )
    except KeyboardInterrupt:
        LOGGER.warning("Ingestion interrupted by user.")
        return 130
    except (IngestionError, OSError) as exc:
        LOGGER.error("Fatal ingestion error (%s): %s", type(exc).__name__, exc)
        return 1

    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0 if manifest.get("overall_status") == "succeeded" else 1


if __name__ == "__main__":
    sys.exit(main())
