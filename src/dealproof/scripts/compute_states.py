"""Script to compute obligation states from aligned candidates."""
import pandas as pd
from datetime import datetime
from dealproof.state.engine import StateEngine

def compute_states():
    print("Loading candidates and data...")
    # We need agreements for effective_quantity/deadline and evidence for received_quantity
    candidates = pd.read_parquet('data/processed/candidates.parquet')
    agreements = pd.read_parquet('data/processed/agreements.parquet')
    evidence = pd.read_parquet('data/processed/evidence.parquet')
    
    # Ensure types for comparison
    candidates['agreement_id'] = candidates['agreement_id'].astype(str)
    agreements['agreement_id'] = agreements['agreement_id'].astype(str)
    evidence['agreement_id'] = evidence['agreement_id'].astype(str)
    
    engine = StateEngine()
    as_of = datetime.now()
    results = []

    # Process each unique obligation (grouped by agreement for now)
    for agreement_id, group in candidates.groupby('agreement_id'):
        # Get agreement metadata
        agmt = agreements[agreements['agreement_id'] == agreement_id].iloc[0]
        
        # Get evidence linked to this agreement
        ev_group = evidence[evidence['agreement_id'] == agreement_id]
        
        # Calculate state
        # Note: mapping logic here is simplified for the prototype
        snapshot = engine.calculate_obligation_state(
            obligation_id=f"obl-{agreement_id}",
            as_of=as_of,
            effective_quantity=float(agmt.get('required_quantity', 100)), # Placeholder logic
            effective_deadline=agmt.get('end_date'),
            valid_evidence=ev_group.to_dict('records'),
            amendment_refs=[]
        )
        
        results.append(snapshot.__dict__)

    print(f"Computed {len(results)} states.")
    pd.DataFrame(results).to_parquet('data/processed/states.parquet')
    print("Saved to data/processed/states.parquet")

if __name__ == "__main__":
    compute_states()
