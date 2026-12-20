"""Unit tests for source-agnostic preprocessing normalizers and quality flags."""

from datetime import date, datetime, timezone
from decimal import Decimal

from dealproof.preprocessing import (
    assess_evidence_validity,
    classify_secop2_execution_type,
    clean_spanish_text,
    compute_content_fingerprint,
    is_cancelled_status,
    is_placeholder_text,
    normalize_id,
    normalize_unit,
    parse_date_or_datetime,
    parse_decimal,
)
from dealproof.schemas import EventType, ValidityStatus


def test_normalize_id_preserves_strings_and_rejects_placeholders() -> None:
    assert normalize_id(" CO1.PCCNTR.12345 ") == "CO1.PCCNTR.12345"
    assert normalize_id("00123") == "00123"
    assert normalize_id(None) is None
    assert normalize_id("   ") is None
    assert normalize_id("N/A") is None
    assert normalize_id("No Aplica") is None


def test_parse_decimal_handles_commas_zero_and_missing() -> None:
    assert parse_decimal("1,250") == Decimal("1250")
    assert parse_decimal("1,250.50") == Decimal("1250.50")
    assert parse_decimal("0") == Decimal("0")
    assert parse_decimal(0) == Decimal("0")
    assert parse_decimal(None) is None
    assert parse_decimal("") is None
    assert parse_decimal("NaN") is None
    assert parse_decimal("not-a-number") is None
    assert parse_decimal(True) is None


def test_parse_date_or_datetime_handles_iso_slash_and_invalid() -> None:
    assert parse_date_or_datetime("2025-06-30") == date(2025, 6, 30)
    assert parse_date_or_datetime("2025-06-30T14:20:00Z") == datetime(
        2025, 6, 30, 14, 20, 0, tzinfo=timezone.utc
    )
    assert parse_date_or_datetime("30/06/2025") == date(2025, 6, 30)
    assert parse_date_or_datetime("07/26/2019 05:00:00 PM") == datetime(2019, 7, 26, 17)
    assert parse_date_or_datetime("01/02/2021 12:00:00 AM") == datetime(2021, 1, 2)
    assert parse_date_or_datetime("invalid-date") is None
    assert parse_date_or_datetime(None) is None


def test_spanish_text_and_unit_preserve_content_and_flag_placeholders() -> None:
    assert clean_spanish_text("  Resma papel carta  ") == "Resma papel carta"
    assert is_placeholder_text("Sin Descripción") is True
    assert is_placeholder_text("--") is True
    assert normalize_unit(" Unidad ") == "Unidad"
    assert normalize_unit("N/A") is None


def test_secop2_execution_type_and_validity_flags() -> None:
    assert classify_secop2_execution_type("Recepción de artículos") == EventType.RECEIPT
    assert classify_secop2_execution_type("Porcentaje") == EventType.PROGRESS_SNAPSHOT
    assert classify_secop2_execution_type("Otro") == EventType.OTHER

    assert is_cancelled_status("Cancelado") is True
    assert is_cancelled_status("Confirmado") is False

    assert assess_evidence_validity("Cancelado") == ValidityStatus.CANCELLED
    assert assess_evidence_validity("Confirmado", is_repeated_snapshot=False) == ValidityStatus.VALID
    assert assess_evidence_validity("Confirmado", is_repeated_snapshot=True) == ValidityStatus.AMBIGUOUS
    assert assess_evidence_validity("Pendiente") == ValidityStatus.UNKNOWN


def test_content_fingerprint_is_deterministic() -> None:
    fp1 = compute_content_fingerprint({"a": "1", "b": 2})
    fp2 = compute_content_fingerprint({"b": 2, "a": "1"})
    assert fp1 == fp2
    assert len(fp1) == 64
