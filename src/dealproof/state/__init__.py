"""Pure deterministic as-of-T obligation state calculation engine."""

from datetime import date, datetime
from decimal import Decimal
from typing import List


class StateSnapshot:
    """Deterministic as-of-T obligation state output with full evidence trace."""
    
    def __init__(self, obligation_id: str, as_of: datetime | date):
        self.obligation_id = obligation_id
        self.as_of = as_of
        
        # Default values for fields that may not be set yet
        self.effective_quantity: Decimal | None = None
        self.effective_deadline: date | datetime | None = None
        self.verified_accepted_quantity: Decimal | None = None
        self.status: str | None = None
        self.uncertainty_reasons: List[str] = []
        self.evidence_refs: List[str] = []
        self.amendment_refs: List[str] = []
        self.rule_version: str = "0.1.0"""
