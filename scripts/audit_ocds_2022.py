"""Read-only, bounded OCDS CSV inventory and minimized local research tables.
Never prints source free text, party identities, contact details or raw rows.
"""
import csv, datetime as dt, hashlib, json, os, pathlib, shutil, time
import duckdb
ROOT=pathlib.Path(__file__).resolve().parents[1]
SOURCE=pathlib.Path(os.environ.get('DEALPROOF_OCDS_DIR','/home/prabath/Downloads/colombia_api_2022.csv/2022'))
OUT=ROOT/'data/processed/ocds_2022_feasibility'
EXCLUDE={'buyer_name','buyer_id','tender_procuringEntity_id','tender_procuringEntity_name','tender_awardAddress_streetAddress','tender_expressionAddress_countryName'}
SPECIAL={'parties':['_link','_link_main','roles'],'parties_additionalIdentifiers':['_link','_link_parties','_link_main','scheme'],'awards_suppliers':['_link','_link_awards','_link_main']}
def q(s): return '"'+s.replace('"','""')+'"'
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 assert shutil.disk_usage(OUT).free>10*1024**3
 c=duckdb.connect(str(OUT/'ocds.duckdb'));c.execute("SET memory_limit='1GB'");c.execute('SET threads=2');c.execute("SET max_temp_directory_size='8GB'");c.execute('SET temp_directory=?',[str(OUT/'tmp')])
 r={'started_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_dir':str(SOURCE),'duckdb_version':duckdb.__version__,'memory_limit':'1GB','files':{}}
 for path in sorted(SOURCE.rglob('*.csv')):
  name=path.stem;start=time.monotonic();st=path.stat()
  with path.open(encoding='utf-8-sig',newline='') as f: h=next(csv.reader(f))
  assert len(h)==len(set(h));keep=SPECIAL.get(name,[x for x in h if x not in EXCLUDE])
  rel="read_csv(?,header=true,all_varchar=true,strict_mode=true,ignore_errors=false,parallel=false,delim=',',quote='\"',escape='\"',null_padding=false,max_line_size=16777216)"
  counts=c.execute('SELECT count(*),'+','.join('count('+q(x)+')' for x in h)+' FROM '+rel,[str(path)]).fetchone()
  c.execute('CREATE OR REPLACE TABLE '+q(name)+' AS SELECT row_number() OVER() AS source_record,'+','.join(map(q,keep))+' FROM '+rel,[str(path)])
  digest=hashlib.sha256()
  with path.open('rb') as f:
   while b:=f.read(8*1024**2):digest.update(b)
  after=path.stat(); assert (after.st_size,after.st_mtime_ns)==(st.st_size,st.st_mtime_ns)
  r['files'][name]={'filename':str(path.relative_to(SOURCE)),'bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'columns':h,'column_count':len(h),'rows':counts[0],'null_counts':dict(zip(h,[counts[0]-x for x in counts[1:]])),'selected_columns':keep,'sha256':digest.hexdigest(),'strict_parse':'passed','size_mtime_unchanged':True,'seconds':round(time.monotonic()-start,2)}
  (OUT/'inventory.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(name,counts[0],'rows; strict parse passed',flush=True)
 r['finished_at_utc']=dt.datetime.now(dt.timezone.utc).isoformat();(OUT/'inventory.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));c.close()
if __name__=='__main__':main()
