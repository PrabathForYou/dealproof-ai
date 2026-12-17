"""Core Pydantic domain models for DealProof AI.

Follows the common DealProof schema in docs/DATASET_SPECIFICATION.md and
docs/SYSTEM_ARCHITECTURE.md:
- IDs are preserved as non-empty strings.
- Unavailable quantities/dates remain None (never silently coerced to 0).
- Original Spanish text, source dataset IDs, and locators are preserved.
- Quality/validity flags distinguish cancelled, repeated-snapshot, and
  unverified records.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _strip_required_str(value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Identifier or required string cannot be empty or whitespace.")
    return cleaned


NonEmptyStr = Annotated[str, Field(min_length=1)]


class EventType(StrEnum):
    """Execution or contractual event category."""

    RECEIPT = "receipt"
    PROGRESS_SNAPSHOT = "progress_snapshot"
    AMENDMENT = "amendment"
    DELAY_NOTICE = "delay_notice"
    OTHER = "other"


class ValidityStatus(StrEnum):
    """Verification status of an execution evidence record."""

    VALID = "valid"
    CANCELLED = "cancelled"
    AMBIGUOUS = "ambiguous"
    INVALID = "invalid"
    UNKNOWN = "unknown"


class RelationLabel(StrEnum):
    """Five-class obligation-to-evidence relation taxonomy."""

    SATISFIES = "satisfies"
    PARTIALLY_SATISFIES = "partially_satisfies"
    MODIFIES = "modifies"
    THREATENS = "threatens"
    UNRELATED = "unrelated"


class AnnotationStatus(StrEnum):
    """Human review status for a candidate obligation-evidence pair."""

    UNREVIEWED = "unreviewed"
    LABELLED = "labelled"
    UNRESOLVED = "unresolved"
    EXCLUDED = "excluded"


class ObligationStatus(StrEnum):
    """Deterministic as-of-T obligation monitoring state."""

    SATISFIED = "satisfied"
    PARTIAL = "partial"
    OVERDUE_INCOMPLETE = "overdue_incomplete"
    PENDING = "pending"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    NEEDS_REVIEW = "needs_review"


class _DealProofBase(BaseModel):
    """Shared strict base configuration for all domain models."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class SourceRef(_DealProofBase):
    """Provenance locator pointing back to an exact source record."""

    dataset_id: NonEmptyStr
    source_locator: NonEmptyStr
    record_fingerprint: str | None = None
    source_url: str | None = None

    @field_validator("dataset_id", "source_locator")
    @classmethod
    def _validate_non_empty(cls, v: str) -> str:
        return _strip_required_str(v)


class Agreement(_DealProofBase):
    """Normalized public procurement agreement metadata (PII omitted)."""

    agreement_id: NonEmptyStr
    process_id: str | None = None
    contract_type: str | None = None
    status: str | None = None
    supplier_id: str | None = None
    buyer_id: str | None = None
    title_or_description: str | None = None
    delivery_conditions: str | None = None
    signed_at: date | datetime | None = None
    start_date: date | datetime | None = None
    end_date: date | datetime | None = None
    source_ref: SourceRef

    @field_validator("agreement_id")
    @classmethod
    def _validate_agreement_id(cls, v: str) -> str:
        return _strip_required_str(v)


class Obligation(_DealProofBase):
    """Measurable goods delivery obligation within an agreement."""

    obligation_id: NonEmptyStr
    agreement_id: NonEmptyStr
    revision_id: NonEmptyStr = "rev-0"
    item_id: str | None = None
    obligation_text: str | None = None
    item_description: str | None = None
    required_quantity: Decimal | None = Field(default=None, gt=Decimal("0"))
    unit: str | None = None
    delivery_deadline: date | datetime | None = None
    conditions: str | None = None
    known_at: datetime | date | None = None
    source_independent: bool = False
    source_ref: SourceRef

    @field_validator("obligation_id", "agreement_id", "revision_id")
    @classmethod
    def _validate_ids(cls, v: str) -> str:
        return _strip_required_str(v)


class Evidence(_DealProofBase):
    """Longitudinal execution record (receipt, progress snapshot, delay notice, etc.)."""

    evidence_id: NonEmptyStr
    agreement_id: NonEmptyStr
    item_id: str | None = None
    original_description: str | None = None
    event_type: EventType
    received_quantity: Decimal | None = Field(default=None, ge=Decimal("0"))
    planned_quantity: Decimal | None = Field(default=None, ge=Decimal("0"))
    awarded_quantity: Decimal | None = Field(default=None, ge=Decimal("0"))
    unit: str | None = None
    expected_date: date | datetime | None = None
    actual_date: date | datetime | None = None
    recorded_at: datetime | date | None = None
    available_at: datetime | date | None = None
    status: str | None = None
    snapshot_or_event_id: str | None = None
    is_cancelled: bool = False
    is_repeated_snapshot: bool = False
    evidence_validity: ValidityStatus = ValidityStatus.UNKNOWN
    source_ref: SourceRef

    @field_validator("evidence_id", "agreement_id")
    @classmethod
    def _validate_ids(cls, v: str) -> str:
        return _strip_required_str(v)


class Amendment(_DealProofBase):
    """Contract modification/addition record with explicit approval and scope flags."""

    amendment_id: NonEmptyStr
    agreement_id: NonEmptyStr
    applicable_obligation_ids: list[str] = Field(default_factory=list)
    description: str | None = None
    amendment_type: str | None = None
    old_quantity: Decimal | None = Field(default=None, ge=Decimal("0"))
    new_quantity: Decimal | None = Field(default=None, gt=Decimal("0"))
    old_deadline: date | datetime | None = None
    new_deadline: date | datetime | None = None
    extended_days: int | None = None
    effective_at: datetime | date | None = None
    available_at: datetime | date | None = None
    approved_at: datetime | date | None = None
    approval_status: str | None = None
    is_approved: bool = False
    is_cancelled: bool = False
    version: str | None = None
    scope_verified: bool = False
    source_ref: SourceRef

    @field_validator("amendment_id", "agreement_id")
    @classmethod
    def _validate_ids(cls, v: str) -> str:
        return _strip_required_str(v)


class CandidateLabel(_DealProofBase):
    """Candidate obligation-evidence pair with optional human-reviewed label."""

    agreement_id: NonEmptyStr
    obligation_id: NonEmptyStr
    evidence_id: NonEmptyStr
    time_t: datetime | date
    relation: RelationLabel | None = None
    annotation_status: AnnotationStatus = AnnotationStatus.UNREVIEWED
    rationale: str | None = None
    annotator_id: str | None = None
    guideline_version: str | None = None

    @field_validator("agreement_id", "obligation_id", "evidence_id")
    @classmethod
    def _validate_ids(cls, v: str) -> str:
        return _strip_required_str(v)


class StateSnapshot(_DealProofBase):
    """Deterministic as-of-T obligation state output with full evidence trace."""

    obligation_id: NonEmptyStr
    as_of: datetime | date
    effective_quantity: Decimal | None = Field(default=None, gt=Decimal("0"))
    effective_deadline: date | datetime | None = None
    verified_accepted_quantity: Decimal | None = Field(default=None, ge=Decimal("0"))
    status: ObligationStatus
    uncertainty_reasons: list[str] = Field(default_factory=list)
    evidence_refs: list[str] = Field(default_factory=list)
    amendment_refs: list[str] = Field(default_factory=list)
    rule_version: NonEmptyStr = "0.1.0"

    @field_validator("obligation_id", "rule_version")
    @classmethod
    def _validate_ids(cls, v: str) -> str:
        return _strip_required_str(v)
