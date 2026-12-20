"""Read-only field audit of the recovered SECOP II strong-screen cohort."""
import json
import os
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
RECOVERED = PROCESSED / "secop2_recovered"
RAW = Path(os.getenv("DEALPROOF_DATA_DIR", "/media/prabath/E67819907819609B/uni/5th year/FYP/datasets"))
OUT = PROCESSED / "secop2_cohort_feasibility"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(config={"memory_limit": "1GB", "threads": 2,
                                "temp_directory": str(OUT / "spill"),
                                "max_temp_directory_size": "8GiB"}) as con:
        con.read_parquet(str(RECOVERED / "recovered_contracts.parquet")).create_view("contracts")
        con.read_parquet(str(RECOVERED / "recovered_modifications.parquet")).create_view("modifications")
        con.execute("""
            CREATE TEMP TABLE receipts AS
            SELECT e.* REPLACE (trim(e."Identificador del Contrato") AS "Identificador del Contrato")
            FROM read_csv(?, header=true, all_varchar=true) e
            WHERE e."Tipo de Ejecucion"='Recepción de artículos'
              AND EXISTS (
                SELECT 1 FROM contracts c
                WHERE c.id_contrato=trim(e."Identificador del Contrato")
                  AND c.tipo_de_contrato IN ('Suministros','Compraventa')
              )
        """, [str(RAW / "execution.csv")])
        con.execute("""
            CREATE TEMP TABLE screened AS
            SELECT "Identificador del Contrato" AS id, *
            FROM receipts
            WHERE "Estado del contrato"='Confirmado'
              AND trim("Descripción") <> ''
              AND lower(trim("Descripción")) NOT IN ('no aplica','n/a','na','sin descripcion','ninguno')
              AND trim("Unidad") <> ''
              AND trim("Fecha de Entrega Esperada") <> ''
              AND trim("Fecha de Entrega Real") <> ''
              AND try_cast(replace("Cantidad adjudicada", ',', '') AS DOUBLE)>0
              AND try_cast(replace("Cantidad Recibida", ',', '') AS DOUBLE)>0
        """)
        con.execute("""
            CREATE TEMP TABLE coverage AS
            WITH rows AS (
              SELECT id,
                 nullif(trim("Referencia de articulos"), '') IS NOT NULL AND
                   lower(trim("Referencia de articulos")) NOT IN ('no definido','no definida','no aplica','n/a','null') AS item,
                 try_cast(replace("Cantidad planeada", ',', '') AS DOUBLE)>0 AS planned,
                 coalesce(try_strptime(trim("Fecha de Entrega Esperada"), '%m/%d/%Y %I:%M:%S %p'),
                          try_cast("Fecha de Entrega Esperada" AS TIMESTAMP)) AS expected,
                 coalesce(try_strptime(trim("Fecha de Entrega Real"), '%m/%d/%Y %I:%M:%S %p'),
                          try_cast("Fecha de Entrega Real" AS TIMESTAMP)) AS actual,
                 coalesce(try_strptime(trim("Fecha Creacion"), '%m/%d/%Y %I:%M:%S %p'),
                          try_cast("Fecha Creacion" AS TIMESTAMP)) AS recorded
              FROM screened
            )
            SELECT id, count(*) AS screened_rows, count(*) FILTER(WHERE item) AS item_rows,
              count(*) FILTER(WHERE planned) AS planned_rows, count(expected) AS expected_rows,
              count(actual) AS actual_rows, count(recorded) AS recorded_rows,
              count(*) FILTER(WHERE item AND planned AND expected IS NOT NULL
                 AND actual IS NOT NULL AND recorded IS NOT NULL) AS joint_rows,
              count(*) FILTER(WHERE actual > recorded) AS actual_after_capture_rows
            FROM rows GROUP BY id
        """)
        con.execute("""
            CREATE TEMP VIEW agreement_fields AS
            SELECT * FROM contracts c JOIN coverage v ON c.id_contrato=v.id
        """)
        queries = {
            "receipt_rows_all_recovered_goods": "SELECT count(*) FROM receipts",
            "receipt_status_in_cohort": """SELECT r."Estado del contrato",count(*),count(DISTINCT v.id)
              FROM receipts r JOIN coverage v ON r."Identificador del Contrato"=v.id GROUP BY 1 ORDER BY 2 DESC""",
            "exact_content_repeats_excluding_creation": """SELECT
               (SELECT count(*) FROM screened) - count(*) FROM
               (SELECT DISTINCT * EXCLUDE ("Fecha Creacion") FROM screened)""",
            "amendments": """SELECT estado_modificacion,count(*),count(DISTINCT id_contrato),
               count(*) FILTER(WHERE fecha_de_aprobacion IS NOT NULL)
               FROM modifications JOIN coverage ON id_contrato=id GROUP BY 1 ORDER BY 2 DESC""",
            "agreements_with_amendments": """SELECT count(DISTINCT id_contrato)
               FROM modifications JOIN coverage ON id_contrato=id""",
            "coverage": """SELECT count(*) agreements,sum(screened_rows) rows,
               count(*) FILTER(WHERE item_rows>0) with_item,sum(item_rows) item_rows,
               count(*) FILTER(WHERE planned_rows>0) with_positive_planned,sum(planned_rows) positive_planned_rows,
               count(*) FILTER(WHERE expected_rows>0) with_parseable_expected,sum(expected_rows) expected_rows,
               count(*) FILTER(WHERE actual_rows>0) with_parseable_actual,sum(actual_rows) actual_rows,
               count(*) FILTER(WHERE recorded_rows>0) with_parseable_capture,sum(recorded_rows) capture_rows,
               count(*) FILTER(WHERE joint_rows>0) with_joint_row,sum(joint_rows) joint_rows,
               count(*) FILTER(WHERE actual_after_capture_rows>0) with_actual_after_capture,
               sum(actual_after_capture_rows) actual_after_capture_rows
               FROM coverage""",
            "contract_metadata": """SELECT count(nullif(trim(proceso_de_compra),'')) process_id,
               count(nullif(trim(referencia_del_contrato),'')) contract_reference,
               count(nullif(trim(codigo_entidad),'')) buyer_code,
               count(nullif(trim(codigo_proveedor),'')) supplier_code,
               count(fecha_de_firma) signing_date, count(fecha_de_inicio_del_contrato) start_date,
               count(fecha_de_fin_del_contrato) end_date,
               count(nullif(trim(condiciones_de_entrega),'')) delivery_conditions,
               count(nullif(trim(urlproceso),'')) process_url,
               count(nullif(trim(descripcion_documentos_tipo),'')) document_type_description
               FROM agreement_fields""",
        }
        result = {}
        for name, query in queries.items():
            cursor = con.execute(query)
            result[name] = {"columns": [col[0] for col in cursor.description],
                            "rows": cursor.fetchall()}
            print(name, result[name], flush=True)
        (OUT / "audit.json").write_text(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
