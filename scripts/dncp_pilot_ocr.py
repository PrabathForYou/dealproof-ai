"""Local-only PDF text extraction and Spanish OCR; no cloud OCR or source uploads."""
import argparse,json,os,pathlib,re,subprocess,time
from dncp_pilot_fetch import OUT

def extract(path,max_pages=30):
 path=pathlib.Path(path).resolve();key=path.stem;resultfile=OUT/'metadata'/(key+'_extraction.json')
 if resultfile.exists():
  previous=json.loads(resultfile.read_text())
  if previous['pages_processed']>=min(previous['pages'],max_pages):return previous
 t=time.monotonic();txt=OUT/'text'/(key+'.txt');subprocess.run(['pdftotext','-layout',str(path),str(txt)],check=True,capture_output=True)
 info=subprocess.run(['pdfinfo',str(path)],capture_output=True,text=True,check=True).stdout
 pages=int(re.search(r'^Pages:\s+(\d+)',info,re.M)[1]);parts=txt.read_text(errors='replace').split('\f');results=[]
 env=os.environ.copy();env['OMP_THREAD_LIMIT']='1';runtime=json.loads((OUT/'tools/runtime_env.json').read_text());env.update({k:v for k,v in runtime.items() if k!='binary'})
 for i in range(min(pages,max_pages)):
  content=parts[i] if i<len(parts) else '';outtxt=OUT/'text'/f'{key}_page_{i+1:03}.txt';method='embedded_text'
  if len(content.strip())<100 and outtxt.exists() and len(outtxt.read_text(errors='replace').strip())>=100:
   method='cached_local_ocr';content=outtxt.read_text(errors='replace')
  elif len(content.strip())<100:
   method='tesseract_spa';prefix=OUT/'images'/f'{key}_page_{i+1:03}'
   subprocess.run(['pdftoppm','-f',str(i+1),'-l',str(i+1),'-scale-to','2000','-png','-singlefile',str(path),str(prefix)],check=True,capture_output=True)
   outbase=OUT/'text'/f'{key}_page_{i+1:03}'
   try:
    subprocess.run([runtime['binary'],str(prefix)+'.png',str(outbase),'-l','spa','--psm','3','txt','tsv'],env=env,check=True,capture_output=True,timeout=45)
   except subprocess.TimeoutExpired:
    method='ocr_timeout_needs_review';outtxt.write_text('')
   content=outtxt.read_text(errors='replace')
  else:outtxt.write_text(content)
  results.append({'page':i+1,'method':method,'text_path':str(outtxt.relative_to(OUT)),'characters':len(content.strip())})
 result={'pdf_path':str(path.relative_to(OUT)),'pages':pages,'pages_processed':len(results),'page_results':results,'seconds':round(time.monotonic()-t,2),'cloud_ocr':False}
 resultfile.write_text(json.dumps(result,indent=2));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('paths',nargs='+');p.add_argument('--max-pages',type=int,default=30);a=p.parse_args()
 for name in a.paths:
  r=extract(name,a.max_pages);print(pathlib.Path(name).name,r['pages_processed'],'of',r['pages'],'pages processed locally;',r['seconds'],'seconds',flush=True)
