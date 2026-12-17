"""Register a documented, successful direct curl download, preserving its bytes.

Call only after observing curl exit 0 / HTTP 200; interrupted files are excluded.
"""
import argparse,pathlib,json,hashlib,datetime,subprocess,urllib.parse
p=argparse.ArgumentParser();p.add_argument('case_id');p.add_argument('role');p.add_argument('url');p.add_argument('file');a=p.parse_args()
root=pathlib.Path(__file__).resolve().parents[1];out=root/'data/processed/paraguay_dncp_round2'
assert urllib.parse.urlparse(a.url).hostname=='www.contrataciones.gov.py'
source=pathlib.Path(a.file);body=source.read_bytes();assert body.lstrip().startswith(b'%PDF');subprocess.run(['pdfinfo',str(source)],capture_output=True,check=True)
key=hashlib.sha256(a.url.encode()).hexdigest();dest=out/'documents'/f'{key}.pdf'
if dest.exists():assert dest.read_bytes()==body
else:dest.write_bytes(body)
mp=out/'acquisition_direct.json';m=json.loads(mp.read_text()) if mp.exists() else {}
m[key]={'url':a.url,'path':str(dest.relative_to(out)),'format':'.pdf','bytes':len(body),'sha256':hashlib.sha256(body).hexdigest(),'status':200,'transport':'direct_curl','transport_exit_code':0,'retrieval_completed_at_utc':datetime.datetime.fromtimestamp(source.stat().st_mtime,datetime.timezone.utc).isoformat()}
mp.write_text(json.dumps(m,indent=2))
cp=out/'cases'/f'{a.case_id}.json';c=json.loads(cp.read_text())
if not any(d['url']==a.url for d in c['documents']):c['documents'].append({'role':a.role,'url':a.url,'path':str(dest.relative_to(out)),'content_review':'not_reviewed','listing_url':c['sources']['documents']['url']})
cp.write_text(json.dumps(c,ensure_ascii=False,indent=2));print('Registered',a.case_id,len(body),'bytes',key[:10])
