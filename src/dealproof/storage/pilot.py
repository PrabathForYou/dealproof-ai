"""DuckDB-backed pilot dataset builder combining storage and SECOP II adapters."""

from __future__ import annotations

import json
import pathlib
from datetime import datetime, timezone

from dealproof.adapters import (
    detect_repeated_snapshots,
    map_contract_row,
    map_execution_row,
    map_modification_row,
)
from dealproof.schemas import Agreement, Amendment, Evidence
from dealproof.storage.duckdb_store import (
    fetch_dicts,
    open_duckdb_connection,
    write_models_parquet,
)


def build_secop2_pilot(
    contracts_parquet: pathlib.Path,
    execution_csv: pathlib.Path,
    out_dir: pathlib.Path,
    modifications_csv: pathlib.Path | None = None,
    modifications_parquet: pathlib.Path | None = None,
    limit: int = 150,
) -> dict[str, object]:
    """Build a bounded, redacted pilot dataset (Parquet + manifest) from SECOP II sources."""
    out_dir.mkdir(parents=True, exist_ok=True)
    con = open_duckdb_connection(memory_limit="1GB", threads=2)

    cohort_rows = fetch_dicts(
        con,
        """
        WITH goods_contracts AS (
            SELECT *
            FROM read_parquet(?)
            WHERE tipo_de_contrato IN ('Suministros', 'Compraventa')
        ),
        strong_ids AS (
            SELECT DISTINCT trim("Identificador del Contrato") AS id_contrato
            FROM read_csv(?, header=true, all_varchar=true)
            WHERE "Tipo de Ejecucion" = 'Recepción de artículos'
              AND "Estado del contrato" = 'Confirmado'
              AND "Descripción" IS NOT NULL AND trim("Descripción") <> ''
              AND lower(trim("Descripción")) NOT IN ('no aplica', 'n/a', 'na', 'sin descripcion', 'ninguno')
              AND "Unidad" IS NOT NULL AND trim("Unidad") <> ''
              AND "Fecha de Entrega Esperada" IS NOT NULL AND trim("Fecha de Entrega Esperada") <> ''
              AND "Fecha de Entrega Real" IS NOT NULL AND trim("Fecha de Entrega Real") <> ''
              AND try_cast(replace("Cantidad adjudicada", ',', '') AS DOUBLE) > 0
              AND try_cast(replace("Cantidad Recibida", ',', '') AS DOUBLE) > 0
        )
        SELECT g.*
        FROM goods_contracts g
        INNER JOIN strong_ids s USING (id_contrato)
        ORDER BY g.id_contrato
        LIMIT ?
        """,
        [str(contracts_parquet), str(execution_csv), limit],
    )

    agreements: list[Agreement] = [
        map_contract_row(row, f"contracts_parquet:{row.get('id_contrato')}") for row in cohort_rows
    ]
    selected_ids = [a.agreement_id for a in agreements]

    evidences: list[Evidence] = []
    amendments: list[Amendment] = []
    rejected_mod_rows = 0

    if selected_ids:
        con.execute("CREATE TEMP TABLE _pilot_ids (id_contrato VARCHAR);")
        con.executemany("INSERT INTO _pilot_ids VALUES (?);", [(cid,) for cid in selected_ids])

        exec_rows = fetch_dicts(
            con,
            """
            SELECT e.*
            FROM read_csv(?, header=true, all_varchar=true) e
            INNER JOIN _pilot_ids p ON trim(e."Identificador del Contrato") = p.id_contrato
            ORDER BY trim(e."Identificador del Contrato"),
                     coalesce(
                         try_strptime(trim(e."Fecha Creacion"), '%m/%d/%Y %I:%M:%S %p'),
                         try_cast(e."Fecha Creacion" AS TIMESTAMP)
                     ) NULLS LAST,
                     e."Fecha Creacion"
            """,
            [str(execution_csv)],
        )
        snapshot_flags = detect_repeated_snapshots(exec_rows)
        for idx, (row, is_rep) in enumerate(zip(exec_rows, snapshot_flags, strict=True), start=1):
            evidences.append(
                map_execution_row(
                    row,
                    f"execution_csv:{row.get('Identificador del Contrato')}:seq:{idx}",
                    is_repeated_snapshot=is_rep,
                )
            )

        if modifications_parquet is not None and modifications_parquet.exists():
            mod_rows = fetch_dicts(
                con,
                """
                SELECT m.*
                FROM read_parquet(?) m
                INNER JOIN _pilot_ids p ON trim(m.id_contrato) = p.id_contrato
                ORDER BY trim(m.id_contrato), m.numero_version
                """,
                [str(modifications_parquet)],
            )
            for idx, row in enumerate(mod_rows, start=1):
                amendments.append(
                    map_modification_row(
                        row,
                        f"modifications_parquet:{row.get('id_contrato')}:seq:{idx}",
                    )
                )
        elif modifications_csv is not None and modifications_csv.exists():
            mod_rows = fetch_dicts(
                con,
                """
                SELECT m.*
                FROM read_csv(
                    ?,
                    auto_detect=false,
                    strict_mode=false,
                    header=true,
                    delim=',',
                    quote='"',
                    escape='"',
                    columns={
                        'ID Contrato': 'VARCHAR',
                        'Identificador modificacion': 'VARCHAR',
                        'Fecha de aprobacion': 'VARCHAR',
                        'Fecha creacion': 'VARCHAR',
                        'Fecha version': 'VARCHAR',
                        'Fecha inicio contrato': 'VARCHAR',
                        'Fecha fin contrato': 'VARCHAR',
                        'Fecha inicio entrega': 'VARCHAR',
                        'Fecha fin entrega': 'VARCHAR',
                        'Descripcion': 'VARCHAR',
                        'Proposito modificacion': 'VARCHAR',
                        'Dias extendidos': 'VARCHAR',
                        'Estado modificacion': 'VARCHAR',
                        'Numero version': 'VARCHAR',
                        'Sustituto version': 'VARCHAR',
                        'Version anterior del contrato': 'VARCHAR',
                        'Valor Modificacion': 'VARCHAR'
                    },
                    store_rejects=true
                ) m
                INNER JOIN _pilot_ids p ON trim(m."ID Contrato") = p.id_contrato
                ORDER BY trim(m."ID Contrato"), m."Numero version"
                """,
                [str(modifications_csv)],
            )
            rejects_tbl = con.execute(
                "SELECT count(*) FROM duckdb_tables() WHERE table_name = 'reject_errors'"
            ).fetchone()
            if rejects_tbl and rejects_tbl[0] > 0:
                rejected_mod_rows = con.execute("SELECT count(DISTINCT line) FROM reject_errors").fetchone()[0]

            for idx, row in enumerate(mod_rows, start=1):
                amendments.append(
                    map_modification_row(
                        row,
                        f"modifications_csv:{row.get('ID Contrato')}:seq:{idx}",
                    )
                )

    write_models_parquet(con, agreements, out_dir / "agreements.parquet")
    write_models_parquet(con, evidences, out_dir / "evidence.parquet")
    write_models_parquet(con, amendments, out_dir / "amendments.parquet")
    con.close()

    manifest: dict[str, object] = {
        "built_at_utc": datetime.now(timezone.utc).isoformat(),
        "cohort_limit": limit,
        "agreements_count": len(agreements),
        "evidence_count": len(evidences),
        "repeated_snapshot_count": sum(1 for e in evidences if e.is_repeated_snapshot),
        "cancelled_evidence_count": sum(1 for e in evidences if e.is_cancelled),
        "amendments_count": len(amendments),
        "rejected_modification_footer_rows": rejected_mod_rows,
    }
    (out_dir / "pilot_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return manifest
