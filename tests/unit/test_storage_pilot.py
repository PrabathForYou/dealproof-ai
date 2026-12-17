"""Unit tests for DuckDB storage and pilot dataset builder."""

import csv
import json
import pathlib

import duckdb

from dealproof.storage import build_secop2_pilot


def test_build_secop2_pilot_end_to_end(tmp_path: pathlib.Path) -> None:
    contracts_parquet = tmp_path / "contracts.parquet"
    execution_csv = tmp_path / "execution.csv"
    modifications_csv = tmp_path / "modifications.csv"
    out_dir = tmp_path / "pilot"

    con = duckdb.connect()
    con.execute(
        f"""
        COPY (
            SELECT
                'CO1.PCCNTR.100' AS id_contrato,
                'CO1.BDOS.100' AS proceso_de_compra,
                'REF-100' AS referencia_del_contrato,
                'Suministros' AS tipo_de_contrato,
                'En ejecución' AS estado_contrato,
                'Compra de impresoras' AS objeto_del_contrato,
                'Proceso impresoras' AS descripcion_del_proceso,
                'PROV-1' AS codigo_proveedor,
                'ENT-1' AS codigo_entidad,
                '2025-01-05' AS fecha_de_firma,
                '2025-01-06' AS fecha_de_inicio_del_contrato,
                '2025-06-30' AS fecha_de_fin_del_contrato,
                'Entrega en almacén' AS condiciones_de_entrega,
                'https://example.org/100' AS urlproceso
        ) TO '{contracts_parquet}' (FORMAT PARQUET);
        """
    )
    con.close()

    with execution_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            [
                "Identificador del Contrato",
                "Tipo de Ejecucion",
                "Nombre del Plan",
                "Fecha de Entrega Esperada",
                "Porcentaje de Avance Esperado",
                "Fecha de Entrega Real",
                "Porcentaje de avance real",
                "Estado del contrato",
                "Referencia de articulos",
                "Descripción",
                "Unidad",
                "Cantidad adjudicada",
                "Cantidad planeada",
                "Cantidad Recibida",
                "Cantidad por Recibir",
                "Fecha Creacion",
            ]
        )
        writer.writerow(
            [
                "CO1.PCCNTR.100",
                "Recepción de artículos",
                "Plan 1",
                "2025-02-15",
                "100",
                "2025-02-10",
                "100",
                "Confirmado",
                "ART-1",
                "Impresora láser",
                "Unidad",
                "10",
                "10",
                "10",
                "0",
                "2025-02-11",
            ]
        )

    with modifications_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            [
                "ID Contrato",
                "Identificador modificacion",
                "Fecha de aprobacion",
                "Fecha creacion",
                "Fecha version",
                "Fecha inicio contrato",
                "Fecha fin contrato",
                "Fecha inicio entrega",
                "Fecha fin entrega",
                "Descripcion",
                "Proposito modificacion",
                "Dias extendidos",
                "Estado modificacion",
                "Numero version",
                "Sustituto version",
                "Version anterior del contrato",
                "Valor Modificacion",
            ]
        )
        writer.writerow(
            [
                "CO1.PCCNTR.100",
                "MOD-100",
                "2025-01-20",
                "2025-01-19",
                "2025-01-20",
                "",
                "",
                "2025-01-20",
                "2025-02-28",
                "Ampliación de plazo",
                "Prórroga",
                "10",
                "Publicado",
                "2",
                "",
                "1",
                "0",
            ]
        )
        fh.write('{"error":"Internal error"}\n')

    manifest = build_secop2_pilot(
        contracts_parquet=contracts_parquet,
        execution_csv=execution_csv,
        out_dir=out_dir,
        modifications_csv=modifications_csv,
        limit=10,
    )

    assert manifest["agreements_count"] == 1
    assert manifest["evidence_count"] == 1
    assert manifest["amendments_count"] == 1
    assert manifest["rejected_modification_footer_rows"] == 1
    assert (out_dir / "agreements.parquet").exists()
    assert (out_dir / "evidence.parquet").exists()
    assert (out_dir / "amendments.parquet").exists()
    saved_manifest = json.loads((out_dir / "pilot_manifest.json").read_text(encoding="utf-8"))
    assert saved_manifest["agreements_count"] == 1
