"""Local PDF triage with explicit, resumable page coverage; never gold annotation."""
import os,sys,json,pathlib,subprocess,re,time
os.environ.setdefault('DNCP_OUTPUT','data/processed/paraguay_dncp_round2')
from dncp_pilot_fetch import OUT

def extract_selected(path,role):
 path=pathlib.Path(path);key=path.stem;meta=OUT/'metadata'/f'{key}_selected.json'
 info=subprocess.check_output(['pdfinfo',str(path)],text=True);pages=int(re.search(r'^Pages:\s+(\d+)',info,re.M)[1])
 textfile=OUT/'text'/f'{key}_native.txt';subprocess.run(['pdftotext','-layout',str(path),str(textfile)],capture_output=True,check=True)
 native=textfile.read_text(errors='replace').split('\f')
 selected=list(range(1,pages+1)) if pages<=6 else sorted(set([1,2,3,pages-1,pages]))
 # Orders often bundle receipts: keep explicit bounded coverage, not automatic totals.
 result=json.loads(meta.read_text()) if meta.exists() else {'pdf':str(path.relative_to(OUT)),'pages':pages,'page_results':{},'cloud_ocr':False}
 runtime=json.loads((OUT/'tools/runtime_env.json').read_text());env=os.environ.copy();env['OMP_THREAD_LIMIT']='1';env.update({k:v for k,v in runtime.items() if k!='binary'})
 for n in selected:
  if str(n) in result['page_results']:continue
  outfile=OUT/'text'/f'{key}_selected_{n:03}.txt';content=native[n-1] if n<=len(native) else '';method='embedded_text'
  if len(content.strip())<100:
   method='local_tesseract_spa';prefix=OUT/'images'/f'{key}_selected_{n:03}'
   subprocess.run(['pdftoppm','-f',str(n),'-l',str(n),'-scale-to','2000','-singlefile','-png',str(path),str(prefix)],check=True,capture_output=True)
   try:
    subprocess.run([runtime['binary'],str(prefix)+'.png',str(outfile.with_suffix('')),'-l','spa','--psm','3','txt','tsv'],env=env,capture_output=True,check=True,timeout=40)
    content=outfile.read_text(errors='replace')
   except (subprocess.TimeoutExpired,subprocess.CalledProcessError):content='';method='ocr_failed'
  else:outfile.write_text(content)
  result['page_results'][str(n)]={'text_path':str(outfile.relative_to(OUT)),'method':method,'characters':len(content.strip())};meta.write_text(json.dumps(result,indent=2))
 result['unprocessed_pages']=[n for n in range(1,pages+1) if str(n) not in result['page_results']];meta.write_text(json.dumps(result,indent=2))
 print(path.stem[:9],role,'extracted',len(result['page_results']),'of',pages,flush=True)
 return result

if __name__=='__main__':
 wanted=sys.argv[1:];jobs=[]
 for f in sorted((OUT/'cases').glob('*.json')):
  c=json.load(open(f))
  if wanted and c['procurement_id'] not in wanted:continue
  for d in c['documents']:
   if pathlib.Path(d['path']).suffix=='.pdf':jobs.append((c['procurement_id'],d))
 for ident,d in jobs:
  print('CASE',ident,flush=True)
  try:extract_selected(OUT/d['path'],d['role'])
  except subprocess.CalledProcessError:
   dest=OUT/'metadata'/f"{pathlib.Path(d['path']).stem}_parse_failure.json"
   dest.write_text(json.dumps({'pdf':d['path'],'error':'poppler_parse_failure','not_used_as_evidence':True},indent=2))
   print('UNPARSEABLE',pathlib.Path(d['path']).stem[:9],flush=True)
