"""Shared date expression: preserve source text; no day/month guessing or timezone conversion."""
from audit_datasets import q

def parsed_date(col):
 return f"coalesce(try_strptime({q(col)}, '%m/%d/%Y %I:%M:%S %p'), try_strptime({q(col)}, '%m/%d/%Y'), try_cast({q(col)} AS TIMESTAMP))"
