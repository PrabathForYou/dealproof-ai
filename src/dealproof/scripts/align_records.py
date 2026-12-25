import pandas as pd
from datetime import datetime
from dealproof.retrieval.candidate_generator import CandidateGenerator

def run_alignment():
    print("Loading datasets...")
    agreements_df = pd.read_parquet('data/processed/agreements.parquet')
    evidence_df = pd.read_parquet('data/processed/evidence.parquet')
    
    # Set as_of to current time
    as_of = datetime.now()
    
    print(f"Generating candidates as of {as_of}...")
    generator = CandidateGenerator(as_of=as_of)
    candidates = generator.generate_candidates(agreements_df, evidence_df)
    
    print(f"Generated {len(candidates)} candidates.")
    
    if candidates:
        candidates_df = pd.DataFrame(candidates)
        candidates_df.to_parquet('data/processed/candidates.parquet')
        print("Saved to data/processed/candidates.parquet")
    else:
        print("No candidates generated.")

if __name__ == "__main__":
    run_alignment()
