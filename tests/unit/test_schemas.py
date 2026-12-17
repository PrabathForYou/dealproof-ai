"""Unit tests for DealProof typed domain schemas."""

from datetime import date, datetime
from decimal import Decimal

import pytest
from pydantic import ValidationError

from dealproof.schemas import (
    Agreement,
    Amendment,
    AnnotationStatus,
    CandidateLabel,
    EventType,
    Evidence,
    Obligation,
    ObligationStatus,
    RelationLabel,
    SourceRef,
    StateSnapshot,
    ValidityStatus,
)


def _sample_ref(dataset_id: str = "jbjy-vk9h", locator: str = "row:1") -> SourceRef:
    return SourceRef(dataset_id=dataset_id, source_locator=locator)


def test_source_ref_rejects_blank_fields() -> None:
    with pytest.raises(ValidationError):
        SourceRef(dataset_id="   ", source_locator="row:1")
    with pytest.raises(ValidationError):
        SourceRef(dataset_id="jbjy-vk9h", source_locator="")


def test_agreement_preserves_spanish_and_nullable_dates() -> None:
    agr = Agreement(
        agreement_id="CO1.PCCNTR.12345",
        contract_type="Suministros",
        title_or_description="Suministro de equipos de cómputo",
        source_ref=_sample_ref(),
    )
    assert agr.agreement_id == "CO1.PCCNTR.12345"
    assert agr.signed_at is None
    assert agr.title_or_description == "Suministro de equipos de cómputo"


def test_obligation_distinguishes_missing_quantity_from_zero() -> None:
    obl = Obligation(
        obligation_id="OBL-1",
        agreement_id="CO1.PCCNTR.12345",
        item_description="Computador portátil",
        required_quantity=None,
        source_ref=_sample_ref(),
    )
    assert obl.required_quantity is None
    assert obl.source_independent is False

    with pytest.raises(ValidationError):
        Obligation(
            obligation_id="OBL-2",
            agreement_id="CO1.PCCNTR.12345",
            required_quantity=Decimal("0"),
            source_ref=_sample_ref(),
        )


def test_evidence_allows_zero_received_and_tracks_cancellation() -> None:
    ev = Evidence(
        evidence_id="EV-1",
        agreement_id="CO1.PCCNTR.12345",
        event_type=EventType.RECEIPT,
        received_quantity=Decimal("0"),
        status="Cancelado",
        is_cancelled=True,
        evidence_validity=ValidityStatus.CANCELLED,
        source_ref=_sample_ref("mfmm-jqmq", "row:42"),
    )
    assert ev.received_quantity == Decimal("0")
    assert ev.is_cancelled is True
    assert ev.evidence_validity == ValidityStatus.CANCELLED

    with pytest.raises(ValidationError):
        Evidence(
            evidence_id="EV-2",
            agreement_id="CO1.PCCNTR.12345",
            event_type=EventType.RECEIPT,
            received_quantity=Decimal("-5"),
            source_ref=_sample_ref("mfmm-jqmq", "row:43"),
        )


def test_amendment_defaults_to_unapproved_and_unverified_scope() -> None:
    amd = Amendment(
        amendment_id="AMD-1",
        agreement_id="CO1.PCCNTR.12345",
        approval_status="Cancelado",
        approved_at=datetime(2025, 6, 1, 10, 0),
        is_cancelled=True,
        source_ref=_sample_ref("u8cx-r425", "row:7"),
    )
    assert amd.is_approved is False
    assert amd.scope_verified is False
    assert amd.applicable_obligation_ids == []


def test_candidate_label_starts_unreviewed_with_blank_relation() -> None:
    pair = CandidateLabel(
        agreement_id="CO1.PCCNTR.12345",
        obligation_id="OBL-1",
        evidence_id="EV-1",
        time_t=date(2025, 6, 15),
    )
    assert pair.relation is None
    assert pair.annotation_status == AnnotationStatus.UNREVIEWED

    labelled = pair.model_copy(
        update={
            "relation": RelationLabel.PARTIALLY_SATISFIES,
            "annotation_status": AnnotationStatus.LABELLED,
        }
    )
    assert labelled.relation == RelationLabel.PARTIALLY_SATISFIES


def test_state_snapshot_and_extra_field_forbid() -> None:
    snap = StateSnapshot(
        obligation_id="OBL-1",
        as_of=date(2025, 6, 30),
        effective_quantity=Decimal("500"),
        verified_accepted_quantity=Decimal("300"),
        status=ObligationStatus.PARTIAL,
        evidence_refs=["EV-1"],
    )
    assert snap.status == ObligationStatus.PARTIAL

    with pytest.raises(ValidationError):
        SourceRef(dataset_id="jbjy-vk9h", source_locator="row:1", extra_col="nope")  # type: ignore[call-arg]
