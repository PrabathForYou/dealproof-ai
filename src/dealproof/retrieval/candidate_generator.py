from datetime import datetime
from typing import List
import pandas as pd
from dealproof.schemas.models import CandidateLabel, AnnotationStatus

class CandidateGenerator:
    def __init__(self, as_of: datetime):
        self.as_of = as_of

    def generate_candidates(self, agreements_df: pd.DataFrame, evidence_df: pd.DataFrame) -> List[dict]:
        # Filter evidence:
        # 1. exclude 'is_cancelled'
        # 2. exclude 'is_repeated_snapshot'
        # 3. check 'available_at' <= self.as_of
        
        # Filter evidence:
        # 1. exclude 'is_cancelled'
        # 2. exclude 'is_repeated_snapshot'
        # 3. check 'available_at' <= self.as_of (use recorded_at as fallback if available_at missing)
        
        evidence_df['available_at'] = pd.to_datetime(evidence_df['available_at'], errors='coerce')
        evidence_df['recorded_at'] = pd.to_datetime(evidence_df['recorded_at'], errors='coerce')
        
        # Fallback for missing available_at
        evidence_df['available_at'] = evidence_df['available_at'].fillna(evidence_df['recorded_at'])
        
        valid_evidence = evidence_df[
            (~evidence_df['is_cancelled']) & 
            (~evidence_df['is_repeated_snapshot']) &
            (evidence_df['available_at'] <= self.as_of)
        ]
        
        candidates = []
        
        # Merge on agreement_id
        # Note: We need a mapping from agreement to obligation. 
        # For this prototype, we assume 1:1 mapping (AgreementID -> ObligationID) 
        # or use AgreementID as temporary ObligationID
        
        joined = pd.merge(
            agreements_df[['agreement_id']],
            valid_evidence[['agreement_id', 'evidence_id']],
            on='agreement_id',
            how='inner'
        )
        
        for _, row in joined.iterrows():
            # In the absence of extracted obligations, we use a placeholder obligation_id
            # or map AgreementID directly if 1:1
            candidate = CandidateLabel(
                agreement_id=row['agreement_id'],
                obligation_id=f"obl-{row['agreement_id']}", # Placeholder
                evidence_id=row['evidence_id'],
                time_t=self.as_of,
                annotation_status=AnnotationStatus.UNREVIEWED,
                relation=None
            )
            candidates.append(candidate.model_dump())
            
        return candidates
