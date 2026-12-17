"""Independent raw execution scan and integrity verification; no raw rows emitted."""
import csv,datetime as dt,hashlib,json,os,pathlib,shutil
import duckdb
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'data/processed/ocds_2022_feasibility'
SOURCE=pathlib.Path(os.environ.get('DEALPROOF_OCDS_DIR','/home/prabath/Downloads/colombia_api_2022.csv/2022'))
SECOP=pathlib.Path(os.environ.get('DEALPROOF_DATA_DIR','/media/prabath/E67819907819609B/uni/5th year/FYP/datasets'))
def q(v):return '"'+v.replace('"','""')+'"'
inv=json.loads((OUT/'inventory.json').read_text());prev=json.loads((ROOT/'data/processed/feasibility_current/audit_summary.json').read_text());R={'verified_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'ocds_files':{},'secop_files':{},'queries':{}}
c=duckdb.connect(str(OUT/'ocds.duckdb'));c.execute("SET memory_limit='1GB'");c.execute('SET threads=2');c.execute("SET max_temp_directory_size='8GB'");c.execute('SET temp_directory=?',[str(OUT/'tmp')])
for name,info in inv['files'].items():
 p=SOURCE/info['filename'];st=p.stat();assert(st.st_size,st.st_mtime_ns)==(info['bytes'],info['mtime_ns'])
 assert c.execute('SELECT count(*) FROM '+q(name)).fetchone()[0]==info['rows']
 R['ocds_files'][name]={'size_mtime_match':True,'count_match':True}
for name in ['execution','contracts','modifications','additions','processes']:
 info=prev['datasets'][name];p=SECOP/(name+'.csv');st=p.stat();assert st.st_size==info['bytes'];assert dt.datetime.fromtimestamp(st.st_mtime,dt.timezone.utc).isoformat()==info['mtime_utc'];R['secop_files'][name]={'size_mtime_matches_previous_audit':True}
# Fresh fingerprint of the full raw execution export, not just the old selected subset.
p=SECOP/'execution.csv';before=p.stat();digest=hashlib.sha256()
with p.open('rb') as f:
 while b:=f.read(8*1024**2):digest.update(b)
R['secop_files']['execution']['sha256']=digest.hexdigest();assert digest.hexdigest()==prev['datasets']['execution']['sha256']
rel="read_csv(?,header=true,all_varchar=true,strict_mode=true,ignore_errors=false,parallel=false,delim=',',quote='\"',escape='\"',null_padding=false,max_line_size=16777216)"
c.execute('CREATE OR REPLACE TEMP TABLE candidate_identifiers AS SELECT id AS candidate FROM contracts UNION SELECT awardID FROM contracts UNION SELECT id FROM main UNION SELECT ocid FROM main UNION SELECT tender_id FROM main')
sql=f'''SELECT count(*) AS execution_rows,count(DISTINCT "Identificador del Contrato") AS agreement_ids,count(*) FILTER(WHERE "Tipo de Ejecucion"='Recepción de artículos') AS receipt_rows,count(DISTINCT "Identificador del Contrato") FILTER(WHERE "Tipo de Ejecucion"='Recepción de artículos') AS receipt_agreements,count(*) FILTER(WHERE EXISTS(SELECT 1 FROM candidate_identifiers a WHERE a.candidate=e."Identificador del Contrato")) AS any_ocds_identifier_matching_rows,count(*) FILTER(WHERE "Tipo de Ejecucion"='Recepción de artículos' AND EXISTS(SELECT 1 FROM contracts a WHERE a.id=e."Identificador del Contrato")) AS contract_matched_receipt_rows FROM {rel} e'''
cur=c.execute(sql,[str(p)]);R['queries']['raw_execution_full_scan']={'sql':sql,'results':[dict(zip([x[0] for x in cur.description],cur.fetchone()))]}
assert R['queries']['raw_execution_full_scan']['results'][0]['execution_rows']==7778580
assert R['queries']['raw_execution_full_scan']['results'][0]['any_ocds_identifier_matching_rows']==0
assert(p.stat().st_size,p.stat().st_mtime_ns)==(before.st_size,before.st_mtime_ns)
R['secop_files']['execution']['post_scan_size_mtime_match']=True
# Independent streaming checks on selected OCDS rows and all file footers via widths.
for name in ['main','contracts','contracts_items']:
 p=SOURCE/(name+'.csv');count=0;badwidth=0
 with p.open(encoding='utf-8-sig',newline='') as f:
  reader=csv.reader(f,strict=True);headers=next(reader)
  for row in reader:count+=1;badwidth+=len(row)!=len(headers)
 assert count==inv['files'][name]['rows'] and badwidth==0
 R['ocds_files'][name]['independent_stream_record_count']=count;R['ocds_files'][name]['wrong_width_records']=badwidth
(OUT/'verification.json').write_text(json.dumps(R,indent=2,default=str));c.close();print(json.dumps(R['queries']['raw_execution_full_scan']['results'][0]),flush=True);print('PASS: independent raw execution scan, source fingerprints/stat checks, hierarchy table counts and three independent streaming counts')
