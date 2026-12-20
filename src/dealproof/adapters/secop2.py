"""SECOP II source adapter mapping raw/recovered records to DealProof schemas."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from dealproof.preprocessing import (
    assess_evidence_validity,
    classify_secop2_execution_type,
    clean_spanish_text,
    compute_content_fingerprint,
    is_cancelled_status,
    normalize_id,
    normalize_unit,
    parse_date_or_datetime,
    parse_decimal,
)
from dealproof.schemas import Agreement, Amendment, Evidence, SourceRef

_SNAPSHOT_EXCLUDED_KEYS = frozenset({"Fecha Creacion", "row_locator"})


def _build_receipt_fingerprint(row: Mapping[str, object]) -> str:
    content = {
        k: (str(v).strip() if v is not None else None)
        for k, v in row.items()
        if k not in _SNAPSHOT_EXCLUDED_KEYS
    }
    return compute_content_fingerprint(content)


def detect_repeated_snapshots(rows: Sequence[Mapping[str, object]]) -> list[bool]:
    """Flag rows that repeat identical execution content (excluding Fecha Creacion)."""
    seen: set[str] = set()
    flags: list[bool] = []
    for row in rows:
        fp = _build_receipt_fingerprint(row)
        if fp in seen:
            flags.append(True)
        else:
            seen.add(fp)
            flags.append(False)
    return flags


def map_contract_row(row: Mapping[str, object], row_locator: str) -> Agreement:
    """Map a SECOP II contract row (recovered API/Parquet) to Agreement."""
    agreement_id = normalize_id(row.get("id_contrato"))
    if agreement_id is None:
        raise ValueError(f"Missing id_contrato at {row_locator}")

    title = clean_spanish_text(row.get("objeto_del_contrato")) or clean_spanish_text(
        row.get("descripcion_del_proceso")
    )
    fingerprint = compute_content_fingerprint(
        {
            "id_contrato": agreement_id,
            "tipo_de_contrato": row.get("tipo_de_contrato"),
            "estado_contrato": row.get("estado_contrato"),
            "fecha_de_firma": row.get("fecha_de_firma"),
        }
    )

    return Agreement(
        agreement_id=agreement_id,
        process_id=normalize_id(row.get("proceso_de_compra")),
        contract_type=clean_spanish_text(row.get("tipo_de_contrato")),
        status=clean_spanish_text(row.get("estado_contrato")),
        supplier_id=normalize_id(row.get("codigo_proveedor")),
        buyer_id=normalize_id(row.get("codigo_entidad")),
        title_or_description=title,
        delivery_conditions=clean_spanish_text(row.get("condiciones_de_entrega")),
        signed_at=parse_date_or_datetime(row.get("fecha_de_firma")),
        start_date=parse_date_or_datetime(row.get("fecha_de_inicio_del_contrato")),
        end_date=parse_date_or_datetime(row.get("fecha_de_fin_del_contrato")),
        source_ref=SourceRef(
            dataset_id="jbjy-vk9h",
            source_locator=row_locator,
            record_fingerprint=fingerprint,
            source_url=clean_spanish_text(row.get("urlproceso")),
        ),
    )


def map_execution_row(
    row: Mapping[str, object],
    row_locator: str,
    is_repeated_snapshot: bool = False,
) -> Evidence:
    """Map a SECOP II execution.csv row to Evidence."""
    agreement_id = normalize_id(row.get("Identificador del Contrato"))
    if agreement_id is None:
        raise ValueError(f"Missing Identificador del Contrato at {row_locator}")

    status = clean_spanish_text(row.get("Estado del contrato"))
    is_cancelled = is_cancelled_status(status)
    content_fp = _build_receipt_fingerprint(row)
    full_fp = compute_content_fingerprint(
        {
            "content_fp": content_fp,
            "fecha_creacion": row.get("Fecha Creacion"),
            "row_locator": row_locator,
        }
    )

    return Evidence(
        evidence_id=f"{agreement_id}:{full_fp[:12]}",
        agreement_id=agreement_id,
        item_id=normalize_id(row.get("Referencia de articulos")),
        original_description=clean_spanish_text(row.get("Descripción")),
        event_type=classify_secop2_execution_type(row.get("Tipo de Ejecucion")),
        received_quantity=parse_decimal(row.get("Cantidad Recibida")),
        planned_quantity=parse_decimal(row.get("Cantidad planeada")),
        awarded_quantity=parse_decimal(row.get("Cantidad adjudicada")),
        unit=normalize_unit(row.get("Unidad")),
        expected_date=parse_date_or_datetime(row.get("Fecha de Entrega Esperada")),
        actual_date=parse_date_or_datetime(row.get("Fecha de Entrega Real")),
        recorded_at=parse_date_or_datetime(row.get("Fecha Creacion")),
        available_at=None,  # Fecha Creacion is capture time, not verified publication time
        status=status,
        snapshot_or_event_id=content_fp[:16],
        is_cancelled=is_cancelled,
        is_repeated_snapshot=is_repeated_snapshot,
        evidence_validity=assess_evidence_validity(status, is_repeated_snapshot),
        source_ref=SourceRef(
            dataset_id="mfmm-jqmq",
            source_locator=row_locator,
            record_fingerprint=full_fp,
        ),
    )


def _first_present(row: Mapping[str, object], *keys: str) -> object:
    for key in keys:
        if key in row and row[key] is not None:
            return row[key]
    return None


def map_modification_row(row: Mapping[str, object], row_locator: str) -> Amendment:
    """Map a SECOP II modifications.csv or SODA u8cx-r425 row to Amendment."""
    agreement_id = normalize_id(_first_present(row, "ID Contrato", "id_contrato"))
    if agreement_id is None:
        raise ValueError(f"Missing ID Contrato at {row_locator}")

    mod_id = normalize_id(
        _first_present(row, "Identificador modificacion", "identificador_modificacion")
    )
    version = normalize_id(_first_present(row, "Numero version", "numero_version"))
    approval_status = clean_spanish_text(
        _first_present(row, "Estado modificacion", "estado_modificacion")
    )
    is_cancelled = is_cancelled_status(approval_status)
    is_approved = (
        not is_cancelled
        and approval_status is not None
        and approval_status.casefold() == "publicado"
    )

    ext_dec = parse_decimal(_first_present(row, "Dias extendidos", "dias_extendidos"))
    extended_days = int(ext_dec) if ext_dec is not None else None

    description = clean_spanish_text(
        _first_present(row, "Descripcion", "descripcion")
    ) or clean_spanish_text(
        _first_present(row, "Proposito modificacion", "proposito_modificacion")
    )
    fingerprint = compute_content_fingerprint(
        {
            "agreement_id": agreement_id,
            "mod_id": mod_id,
            "version": version,
            "approval_status": approval_status,
            "row_locator": row_locator,
        }
    )

    return Amendment(
        amendment_id=mod_id or f"{agreement_id}:mod:{fingerprint[:12]}",
        agreement_id=agreement_id,
        applicable_obligation_ids=[],  # Must be verified at obligation level
        description=description,
        amendment_type=clean_spanish_text(
            _first_present(row, "Proposito modificacion", "proposito_modificacion")
        ),
        new_deadline=parse_date_or_datetime(
            _first_present(row, "Fecha fin entrega", "fecha_fin_contrato")
        ),
        extended_days=extended_days,
        effective_at=parse_date_or_datetime(
            _first_present(row, "Fecha inicio entrega", "fecha_inicio_contrato")
        ),
        available_at=parse_date_or_datetime(
            _first_present(row, "Fecha de aprobacion", "fecha_de_aprobacion")
        ),
        approved_at=parse_date_or_datetime(
            _first_present(row, "Fecha de aprobacion", "fecha_de_aprobacion")
        ),
        approval_status=approval_status,
        is_approved=is_approved,
        is_cancelled=is_cancelled,
        version=version,
        scope_verified=False,
        source_ref=SourceRef(
            dataset_id="u8cx-r425",
            source_locator=row_locator,
            record_fingerprint=fingerprint,
        ),
    )
