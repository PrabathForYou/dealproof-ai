"""Source-agnostic normalization and data-quality helpers for DealProof AI.

Design rules (docs/DATASET_SPECIFICATION.md):
- Never silently coerce missing or invalid quantities/dates to zero or defaults.
- Preserve original Spanish text; only trim whitespace and flag placeholders.
- Keep unit strings/codes as-is unless a verified conversion applies.
- Separate cancellation and repeated-snapshot detection from raw row ingestion.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from dealproof.schemas import EventType, ValidityStatus

_PLACEHOLDER_TOKENS = frozenset(
    {
        "",
        "-",
        "--",
        ".",
        "n/a",
        "na",
        "n.a",
        "n.a.",
        "null",
        "none",
        "nan",
        "ninguno",
        "ninguna",
        "no aplica",
        "no definido",
        "no definida",
        "sin descripcion",
        "sin descripción",
        "sin informacion",
        "sin información",
    }
)

_THOUSANDS_COMMA_RE = re.compile(r"^-?\d{1,3}(,\d{3})+(\.\d+)?$")


def normalize_id(value: object) -> str | None:
    """Return a trimmed string ID, or None if missing/placeholder."""
    if value is None:
        return None
    text = str(value).strip()
    if text.lower() in _PLACEHOLDER_TOKENS:
        return None
    return text


def clean_spanish_text(value: object) -> str | None:
    """Preserve original Spanish text trimmed, returning None for empty/placeholders."""
    if value is None:
        return None
    text = str(value).strip()
    if text.lower() in _PLACEHOLDER_TOKENS:
        return None
    return text


def is_placeholder_text(value: object) -> bool:
    """Return True if value is None, blank, or a known placeholder token."""
    return clean_spanish_text(value) is None


def normalize_unit(value: object) -> str | None:
    """Trim unit label/code without inventing unverified unit conversions."""
    return clean_spanish_text(value)


def extract_url(value: object) -> str | None:
    """Extract a URL string from either a plain string or a SODA API ``{'url': ...}`` dict."""
    if value is None:
        return None
    if isinstance(value, Mapping):
        return clean_spanish_text(value.get("url"))
    return clean_spanish_text(value)


def parse_decimal(value: object) -> Decimal | None:
    """Parse numeric values including comma-grouped strings; return None on missing/invalid."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, Decimal):
        return value if value.is_finite() else None
    if isinstance(value, int):
        return Decimal(value)

    text = str(value).strip()
    if text.lower() in _PLACEHOLDER_TOKENS:
        return None

    # Handle US/SECOP comma-grouped thousands like "1,250" or "1,250.50"
    if _THOUSANDS_COMMA_RE.match(text):
        text = text.replace(",", "")

    try:
        dec = Decimal(text)
    except InvalidOperation:
        return None
    return dec if dec.is_finite() else None


def parse_date_or_datetime(value: object) -> date | datetime | None:
    """Parse ISO, day-first dates, or SECOP II month-first AM/PM timestamps."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return value

    text = str(value).strip()
    if text.lower() in _PLACEHOLDER_TOKENS:
        return None

    iso_candidate = text[:-1] + "+00:00" if text.endswith("Z") else text
    try:
        if "T" in iso_candidate or " " in iso_candidate or ":" in iso_candidate:
            return datetime.fromisoformat(iso_candidate)
        return date.fromisoformat(iso_candidate)
    except ValueError:
        pass

    for fmt in ("%m/%d/%Y %I:%M:%S %p", "%d/%m/%Y %H:%M:%S", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            parsed = datetime.strptime(text, fmt)
            return parsed if "%S" in fmt else parsed.date()
        except ValueError:
            continue
    return None


def classify_secop2_execution_type(raw_type: object) -> EventType:
    """Map SECOP II 'Tipo de Ejecucion' to EventType."""
    cleaned = clean_spanish_text(raw_type)
    if cleaned is None:
        return EventType.OTHER
    lowered = cleaned.casefold()
    if lowered == "recepción de artículos" or lowered == "recepcion de articulos":
        return EventType.RECEIPT
    if lowered == "porcentaje":
        return EventType.PROGRESS_SNAPSHOT
    return EventType.OTHER


def is_cancelled_status(status: object) -> bool:
    """Return True if a status string indicates cancellation."""
    cleaned = clean_spanish_text(status)
    return cleaned is not None and cleaned.casefold() == "cancelado"


def assess_evidence_validity(status: object, is_repeated_snapshot: bool = False) -> ValidityStatus:
    """Determine initial evidence validity from status and snapshot-repetition flag."""
    if is_cancelled_status(status):
        return ValidityStatus.CANCELLED
    cleaned = clean_spanish_text(status)
    if cleaned is None:
        return ValidityStatus.UNKNOWN
    if cleaned.casefold() == "confirmado":
        return ValidityStatus.AMBIGUOUS if is_repeated_snapshot else ValidityStatus.VALID
    return ValidityStatus.UNKNOWN


def compute_content_fingerprint(fields: dict[str, object]) -> str:
    """Compute a stable SHA-256 hex fingerprint over normalized key-value pairs."""
    canonical = json.dumps(fields, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
