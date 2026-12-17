"""Bounded local-only DNCP document acquisition with immutable URL cache and provenance.
Source text and documents are untrusted data; no raw personal content is logged.
"""
import datetime as dt,hashlib,json,os,pathlib,time,urllib.request,urllib.parse,urllib.error,subprocess
from html.parser import HTMLParser
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/os.environ.get('DNCP_OUTPUT','data/processed/paraguay_dncp_pilot')
os.umask(0o077)
for d in ['html','documents','text','images','metadata','tools']: (OUT/d).mkdir(parents=True,exist_ok=True)
class Parser(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.rows=[];self.row=None;self.cell=None;self.anchor=None
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='tr':self.row=[]
  if tag in ['td','th']:self.cell={'text':'','links':[]}
  if tag=='a':self.anchor={'href':a.get('href',''),'text':'','attrs':a}
 def handle_data(self,data):
  if self.cell is not None:self.cell['text']+=data
  if self.anchor is not None:self.anchor['text']+=data
 def handle_endtag(self,tag):
  if tag=='a' and self.anchor is not None:
   self.anchor['text']=' '.join(self.anchor['text'].split());self.links.append(self.anchor)
   if self.cell is not None:self.cell['links'].append(self.anchor)
   self.anchor=None
  if tag in ['td','th'] and self.cell is not None:
   self.cell['text']=' '.join(self.cell['text'].split())
   if self.row is not None:self.row.append(self.cell)
   self.cell=None
  if tag=='tr' and self.row is not None:
   self.rows.append(self.row);self.row=None
class Fetcher:
 max_cached_urls=350
 def __init__(self):
  self.path=OUT/os.environ.get('DNCP_MANIFEST','acquisition.json');self.records=json.loads(self.path.read_text()) if self.path.exists() else {};self.last=0
 def fetch(self,url,kind='html',limit=20*1024**2):
  url=urllib.parse.urljoin('https://www.contrataciones.gov.py',url)
  if urllib.parse.urlparse(url).hostname not in ['www.contrataciones.gov.py','contrataciones.gov.py','static.dncp.gov.py','tienda.dncp.gov.py','ordenes.dncp.gov.py']:raise ValueError('Unexpected source host')
  key=hashlib.sha256(url.encode()).hexdigest()
  if key in self.records and self.records[key].get('path'):
   p=OUT/self.records[key]['path']
   if p.exists() and p.stat().st_size==self.records[key].get('bytes') and hashlib.sha256(p.read_bytes()).hexdigest()==self.records[key].get('sha256'):return p
  if self.max_cached_urls is not None and len(self.records)>=self.max_cached_urls:raise RuntimeError('Pilot request budget exceeded')
  time.sleep(max(0,0.8-(time.monotonic()-self.last)))
  started=dt.datetime.now(dt.timezone.utc).isoformat();entry={'url':url,'retrieved_at_utc':started}
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'DealProof-AI-research-pilot/0.1','Accept':'*/*'})
   if os.environ.get('DNCP_CURL')=='1':
    response=subprocess.run(['curl','--silent','--show-error','--location','--max-time','20','--connect-timeout','10','--max-filesize',str(limit),'--write-out','\n%{http_code}\n%{url_effective}',url],capture_output=True,timeout=25)
    if response.returncode:raise RuntimeError('curl transport failed: '+str(response.returncode))
    body,status,final_url=response.stdout.rsplit(b'\n',2);entry.update(status=int(status),final_url=final_url.decode())
    if int(status)!=200:raise RuntimeError('HTTP retrieval failed')
   else:
    with urllib.request.urlopen(req,timeout=40) as response:
     body=response.read(limit+1);entry.update(status=response.status,content_type=response.headers.get('Content-Type'),final_url=response.url)
   if len(body)>limit:raise RuntimeError('Source exceeds per-document byte limit')
   if sum(v.get('bytes',0) for v in self.records.values())+len(body)>350*1024**2:raise RuntimeError('Pilot total byte budget exceeded')
   suffix='.pdf' if body.lstrip().startswith(b'%PDF') else '.zip' if body.startswith(b'PK\x03\x04') else '.html' if kind=='html' else '.bin'
   dest=OUT/('html' if kind=='html' else 'documents')/(key+suffix);partial=dest.with_suffix('.part');partial.write_bytes(body);partial.replace(dest)
   entry.update(bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),path=str(dest.relative_to(OUT)),format=suffix)
  except Exception as exc:entry.update(error=type(exc).__name__,status=getattr(exc,'code',entry.get('status')))
  self.last=time.monotonic();self.records[key]=entry;temp=self.path.with_suffix('.tmp');temp.write_text(json.dumps(self.records,ensure_ascii=False,indent=2));temp.replace(self.path)
  if 'path' not in entry:raise RuntimeError('Acquisition failed; see private manifest status')
  return OUT/entry['path']
 def html(self,url):
  p=self.fetch(url);parser=Parser();parser.feed(p.read_text(encoding='utf-8',errors='replace'));return parser,p
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('url');p.add_argument('--document',action='store_true');a=p.parse_args();f=Fetcher();path=f.fetch(a.url,'document' if a.document else 'html');print(path)
