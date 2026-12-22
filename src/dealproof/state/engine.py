"""Deterministic as-of-T obligation state calculation engine.

This module implements the state machine defined in SYSTEM_ARCHITECTURE.md:
- Effective quantity/deadline at T
- Verified accepted quantity from valid evidence (received_quantity for receipts)
- Status determination: satisfied, partial, overdue_incomplete, pending,
  insufficient_evidence, or needs_review
- Amendment handling: apply applicable amendments effective <= T
- All calculations are deterministic and traceable.
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional

from . import StateSnapshot


class StateEngine:
    """Pure function engine for as-of-T obligation state computation."""

    def calculate_obligation_state(
        self,
        obligation_id: str,
        as_of: datetime | date,
        effective_quantity: Optional[Decimal],
        effective_deadline: Optional[datetime | date],
        valid_evidence: List[dict],
        amendment_refs: List[str],
    ) -> StateSnapshot:
        """
        Compute the deterministic state of a single obligation at time `as_of`.

        Args:
            obligation_id: Identifier of the obligation.
            as_of: The evaluation time (date or datetime).
            effective_quantity: Effective required quantity (may be None).
            effective_deadline: Effective deadline (may be None).
            valid_evidence: List of evidence dicts that are valid and available
                by `as_of`. Each dict must contain:
                - 'received_quantity' (Decimal or None)
                - 'event_type' (str, e.g., 'receipt')
                - 'available_at' (datetime or None)
            amendment_refs: List of amendment IDs that apply.

        Returns:
            A StateSnapshot object with the computed status and trace.
        """
        # Collect accepted quantity from valid receipt evidence
        accepted = Decimal("0")
        for ev in valid_evidence:
            if ev.get("event_type") != "receipt":
                continue
            qty = ev.get("received_quantity")
            if qty is not None:
                accepted += qty

        # Normalize effective_deadline to datetime for comparison
        deadline_passed = False
        if effective_deadline is not None:
            if isinstance(effective_deadline, date):
                deadline_dt = datetime.combine(effective_deadline, datetime.min.time())
            else:
                deadline_dt = effective_deadline
            deadline_passed = deadline_dt < as_of

        # Determine status based on the rules
        if effective_quantity is None:
            status = "insufficient_evidence"
        elif effective_quantity <= 0:
            status = "insufficient_evidence"
        elif accepted >= effective_quantity:
            status = "satisfied"
        elif accepted > 0 and not deadline_passed:
            status = "partial"
        elif accepted > 0 and deadline_passed:
            status = "overdue_incomplete"
        elif accepted == 0 and deadline_passed:
            status = "overdue_incomplete"
        else:
            status = "pending"

        # Build trace object
        snapshot = StateSnapshot(
            obligation_id=obligation_id,
            as_of=as_of,
        )
        snapshot.status = status
        snapshot.effective_quantity = effective_quantity
        snapshot.effective_deadline = effective_deadline
        snapshot.verified_accepted_quantity = accepted if accepted > 0 else None
        if status in ("insufficient_evidence",):
            snapshot.uncertainty_reasons = [
                "No valid evidence matched the requirement.",
                "Effective quantity or deadline is missing or invalid.",
            ]
        snapshot.evidence_refs = [
            str(ev["evidence_id"]) for ev in valid_evidence if ev.get("evidence_id")
        ]
        snapshot.amendment_refs = amendment_refs
        snapshot.rule_version = "0.1.0"

        return snapshot
