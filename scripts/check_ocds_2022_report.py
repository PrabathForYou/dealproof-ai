"""Final independent evidence/report consistency and direct source-locator checks."""
import csv,datetime as dt,hashlib,json,os,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'data/processed/ocds_2022_feasibility';SOURCE=pathlib.Path(os.environ.get('DEALPROOF_OCDS_DIR','/home/prabath/Downloads/colombia_api_2022.csv/2022'))
def read(n):return json.loads((OUT/n).read_text())
inv=read('inventory.json');p=read('profiles.json')['queries'];v=read('verification.json');diagnostics=read('unmatched_diagnostics.json');checks=[]
assert len(inv['files'])==14
assert all(d['strict_parse']=='passed' and d['size_mtime_unchanged'] for d in inv['files'].values());checks.append('14 strict CSV parses and source scan consistency checks')
for name,d in inv['files'].items():
 st=(SOURCE/d['filename']).stat();assert(st.st_size,st.st_mtime_ns)==(d['bytes'],d['mtime_ns'])
checks.append('14 final original source size/mtime checks')
raw=v['queries']['raw_execution_full_scan']['results'][0]
assert raw=={'execution_rows':7778580,'agreement_ids':673510,'receipt_rows':4146493,'receipt_agreements':32689,'any_ocds_identifier_matching_rows':0,'contract_matched_receipt_rows':0};checks.append('full raw execution scope and zero identifier overlaps')
assert p['main_plataforma']['results']==[{'plataforma':'SECOPI','rows':317090}]
assert p['main_tag']['results']==[{'tag':'compiled','rows':317090}];checks.append('SECOP I platform and compiled tags')
assert p['stage_identity']['results'][0]=={'contract_item_rows':276570,'same_tender_item_content':276570,'same_award_item_content':276570}
assert p['item_profile_contracts_items']['results'][0]['description_equals_classification']==276570;checks.append('classification content, item counts and cross-stage repetitions')
assert len(diagnostics)==len({d['contract_id'] for d in diagnostics})==10
for d in diagnostics:assert d['diagnostic_only'] and d['matched_receipt_records']==0 and not d['original_requirement_verified'] and d['relation_label'] is None
for name,source_key in [('main','main_source_record'),('contracts','contract_source_record'),('contracts_items','item_source_record')]:
 wanted={int(d[source_key]):d for d in diagnostics}
 with (SOURCE/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
  for i,row in enumerate(csv.DictReader(f),1):
   if i not in wanted:continue
   case=wanted.pop(i)
   if name=='main':assert row['ocid']==case['ocid'] and row['uri']==case['source_uri']
   elif name=='contracts':assert row['id']==case['contract_id'] and row['dateSigned']==case['dateSigned']
   else:
    assert row['id']==case['item_id'] and row['classification_id']==case['classification_code']
    assert hashlib.sha256(row['description'].encode()).hexdigest()==case['description_sha256']
   if not wanted:break
 assert not wanted
checks.append('ten unmatched diagnostics checked directly in three original CSVs; no gold labels')
report=(ROOT/'docs/OCDS_DATASET_FEASIBILITY_REPORT.md').read_text()
for s in ['Verdict: FAIL','317,090','276,570','7,778,580','4,146,493','New matched agreements: 0','not ten successful research cases']:
 assert s in report.replace("**", ""),s
assert all(d['filename'] in report and all('`'+h+'`' in report for h in d['columns']) for d in inv['files'].values());checks.append('report verdict, scope, counts and complete header appendix')
result={'checked_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'passed':checks,'verified_matched_agreements':0,'verified_obligations':0,'gold_labels':0,'training_performed':False}
(OUT/'final_verification.json').write_text(json.dumps(result,indent=2))
files=[ROOT/'scripts'/name for name in ['audit_ocds_2022.py','profile_ocds_2022.py','verify_ocds_2022.py','extend_ocds_2022.py','ocds_2022_diagnostics.py','render_ocds_2022_report.py','check_ocds_2022_report.py']]+[ROOT/'docs/OCDS_DATASET_FEASIBILITY_REPORT.md',ROOT/'requirements-audit.txt']
(OUT/'run_manifest.json').write_text(json.dumps({'recorded_at_utc':result['checked_at_utc'],'files':{str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files},'new_source':str(SOURCE),'output':str(OUT),'duckdb_memory':'1GB','threads':2,'max_spill':'8GB','raw_data_uploaded':False,'training_performed':False},indent=2))
print('PASS:',len(checks),'final checks; ten unmatched diagnostic locators verified; matched agreement and gold counts remain zero.')
