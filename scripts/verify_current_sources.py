"""Verify source immutability, error footers and cases against CSV records directly."""
import csv, datetime as dt, hashlib, json, os, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=pathlib.Path(os.environ.get('DEALPROOF_AUDIT_OUT',ROOT/'data/processed/feasibility_current'))
DATA=pathlib.Path(os.environ['DEALPROOF_DATA_DIR'])
a=json.loads((OUT/'audit_summary.json').read_text())
cases=json.loads((OUT/'extended_cases.json').read_text())
result={'checked_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'files':{},'case_csv_checks':0}
old=json.loads((ROOT/'data/processed/feasibility/audit_summary.json').read_text())
schema={}
for name,d in a['datasets'].items():
 path=DATA/(name+'.csv'); st=path.stat()
 assert st.st_size==d['bytes']
 assert dt.datetime.fromtimestamp(st.st_mtime,dt.timezone.utc).isoformat()==d['mtime_utc']
 with path.open('rb') as f:
  f.seek(max(0,st.st_size-512)); tail=f.read()
 result['files'][name]={'size_mtime_match':True,'ends_in_internal_error':b'Internal error' in tail and b'500' in tail,'sha256_matches_prior_audit':d['sha256']==old['datasets'][name]['sha256']}
 meta=json.loads((OUT/(name+'_metadata.json')).read_text())
 types={c['name']:c['dataTypeName'] for c in meta['columns'] if c.get('position',-1)>=0}
 schema[name]=[{'export_column':h,'official_type':types.get(h,'unmatched: verify')} for h in d['headers']]
# Independent direct CSV checks of logical record locators. Never emit raw text.
wanted={int(x['execution_logical_record']):x for x in cases}
with (DATA/'execution.csv').open(encoding='utf-8-sig',newline='') as f:
 reader=csv.DictReader(f)
 for i,row in enumerate(reader,1):
  if i not in wanted: continue
  case=wanted.pop(i)
  assert row['Identificador del Contrato']==case['agreement_id']
  assert hashlib.sha256(row['Referencia de articulos'].encode()).hexdigest()[:12]==case['item_reference_hash']
  for col,value in case['example_fields'].items(): assert (row[col] or None)==value
  result['case_csv_checks']+=1
  if not wanted: break
assert not wanted
(OUT/'source_verification.json').write_text(json.dumps(result,indent=2))
(OUT/'schema_catalog.json').write_text(json.dumps(schema,ensure_ascii=False,indent=2))
print(json.dumps(result,indent=2))
