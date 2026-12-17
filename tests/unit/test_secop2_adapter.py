"""Unit tests for pure SECOP II source-to-schema adapter mappers."""

from datetime import date
from decimal import Decimal

import pytest

from dealproof.adapters import (
    detect_repeated_snapshots,
    map_contract_row,
    map_execution_row,
    map_modification_row,
)
from dealproof.schemas import EventType, ValidityStatus


def test_map_contract_row_preserves_spanish_and_omits_missing_id() -> None:
    agr = map_contract_row(
        {
            "id_contrato": "CO1.PCCNTR.999",
            "proceso_de_compra": "CO1.BDOS.111",
            "tipo_de_contrato": "Suministros",
            "estado_contrato": "En ejecución",
            "objeto_del_contrato": "Suministro de papelería",
            "codigo_proveedor": "PROV-1",
            "codigo_entidad": "ENT-1",
            "fecha_de_firma": "2025-01-10",
            "urlproceso": "https://example.org/proc/1",
        },
        row_locator="contracts_parquet:CO1.PCCNTR.999",
    )
    assert agr.agreement_id == "CO1.PCCNTR.999"
    assert agr.contract_type == "Suministros"
    assert agr.signed_at == date(2025, 1, 10)
    assert agr.source_ref.dataset_id == "jbjy-vk9h"

    with pytest.raises(ValueError):
        map_contract_row({"id_contrato": "   "}, row_locator="row:0")


def test_detect_repeated_snapshots_and_map_execution_row() -> None:
    row1 = {
        "Identificador del Contrato": "CO1.PCCNTR.999",
        "Tipo de Ejecucion": "Recepción de artículos",
        "Estado del contrato": "Confirmado",
        "Referencia de articulos": "ITEM-1",
        "Descripción": "Resma de papel",
        "Unidad": "Unidad",
        "Cantidad adjudicada": "1,000",
        "Cantidad planeada": "1,000",
        "Cantidad Recibida": "400",
        "Fecha de Entrega Esperada": "2025-03-01",
        "Fecha de Entrega Real": "2025-02-25",
        "Fecha Creacion": "2025-02-26",
    }
    row2_repeat = {**row1, "Fecha Creacion": "2025-02-27"}
    row3_cancelled = {**row1, "Estado del contrato": "Cancelado", "Cantidad Recibida": "0"}

    flags = detect_repeated_snapshots([row1, row2_repeat, row3_cancelled])
    assert flags == [False, True, False]

    ev1 = map_execution_row(row1, "exec:1", is_repeated_snapshot=flags[0])
    ev2 = map_execution_row(row2_repeat, "exec:2", is_repeated_snapshot=flags[1])
    ev3 = map_execution_row(row3_cancelled, "exec:3", is_repeated_snapshot=flags[2])

    assert ev1.event_type == EventType.RECEIPT
    assert ev1.awarded_quantity == Decimal("1000")
    assert ev1.received_quantity == Decimal("400")
    assert ev1.evidence_validity == ValidityStatus.VALID
    assert ev1.available_at is None

    assert ev2.is_repeated_snapshot is True
    assert ev2.evidence_validity == ValidityStatus.AMBIGUOUS

    assert ev3.is_cancelled is True
    assert ev3.evidence_validity == ValidityStatus.CANCELLED


def test_map_modification_row_separates_approval_and_cancellation() -> None:
    pub = map_modification_row(
        {
            "ID Contrato": "CO1.PCCNTR.999",
            "Identificador modificacion": "MOD-1",
            "Estado modificacion": "Publicado",
            "Fecha de aprobacion": "2025-02-15",
            "Dias extendidos": "15",
            "Numero version": "2",
        },
        row_locator="mod:1",
    )
    assert pub.is_approved is True
    assert pub.is_cancelled is False
    assert pub.extended_days == 15
    assert pub.scope_verified is False

    canc = map_modification_row(
        {
            "ID Contrato": "CO1.PCCNTR.999",
            "Identificador modificacion": "MOD-2",
            "Estado modificacion": "Cancelado",
            "Fecha de aprobacion": "2025-02-16",
        },
        row_locator="mod:2",
    )
    assert canc.is_approved is False
    assert canc.is_cancelled is True
