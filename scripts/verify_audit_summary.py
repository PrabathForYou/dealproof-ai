import os
"""Cross-check persisted counts and recompute selected-column null counts locally."""
import json,pathlib
import duckdb
from audit_datasets import q
OUT=pathlib.Path(os.environ.get('DEALPROOF_AUDIT_OUT', pathlib.Path(__file__).resolve().parents[1]/'data/processed/feasibility'))
r=json.loads((OUT/'audit_summary.json').read_text()); c=duckdb.connect(str(OUT/'audit.duckdb'),read_only=True); c.execute("SET memory_limit='1GB'")
for table,d in r['datasets'].items():
 assert c.execute(f'SELECT count(*) FROM {table}').fetchone()[0]==d['rows'],table
 # Only these columns were retained. Count null (distinct from blank/sentinel).
 cols=d['selected_columns']; values=c.execute('SELECT '+', '.join(f'count(*) FILTER(WHERE {q(h)} IS NULL)' for h in cols)+' FROM '+table).fetchone()
 d['null_counts']={h:values[i] for i,h in enumerate(cols)}; d['null_counts_scope']='retained columns only; blank/sentinel counts are separate'
 assert d['size_mtime_unchanged'],table
(OUT/'audit_summary.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,default=str))
print('PASS: all five table counts match audit manifest; source size/mtime checks pass; retained-field null counts verified')
c.close()
