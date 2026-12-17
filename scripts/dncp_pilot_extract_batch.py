"""Extract only the small pilot's acquired PDFs, serially, with explicit page bounds."""
import datetime as dt,json,pathlib,time,sys
from dncp_pilot_fetch import OUT
from dncp_pilot_ocr import extract
saved=json.loads((OUT/'extraction_batch.json').read_text()) if (OUT/'extraction_batch.json').exists() else {}
results=saved.get('results',{});start=time.monotonic();page_budget=saved.get('remaining_page_budget',220);done=False;new_docs=0;max_docs=int(sys.argv[sys.argv.index('--max-docs')+1]) if '--max-docs' in sys.argv else 50
while time.monotonic()-start<3600:
 path=OUT/'pilot_discovery.json'
 try:pilot=json.loads(path.read_text()) if path.exists() else {'cases':[]}
 except json.JSONDecodeError:time.sleep(1);continue
 jobs=[]
 import subprocess,re
 for case in pilot['cases']:
  for doc in case['documents']:
   if doc['format']!='.pdf' or doc['path'] in results:continue
   info=subprocess.run(['pdfinfo',str(OUT/doc['path'])],capture_output=True,text=True).stdout
   found=re.search(r'^Pages:\s+(\d+)',info,re.M);pages=int(found[1]) if found else 999
   jobs.append((pages,case,doc))
 for pages,case,doc in sorted(jobs,key=lambda x:x[0]):
  if new_docs>=max_docs:break
  if page_budget<=0:results[doc['path']]={'not_processed':'pilot page budget exhausted'};continue
  result=extract(OUT/doc['path'],min(35,page_budget));new_docs+=1;page_budget-=result['pages_processed'];results[doc['path']]=result
  (OUT/'extraction_batch.json').write_text(json.dumps({'started_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'results':results,'remaining_page_budget':page_budget},indent=2))
  print('Extracted',case['procurement_id'],doc['role'],result['pages_processed'],'of',result['pages'],'pages',flush=True)
 if len(pilot['cases'])==11 or '--once' in sys.argv:done=len(pilot['cases'])==11;break
 time.sleep(3)
print('Pilot acquisition complete:',done,'documents extracted or flagged:',len(results),'page budget remaining:',page_budget,flush=True)
