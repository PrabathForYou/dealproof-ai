"""Recheck the old dossiers for publicly linked order/acknowledgment evidence."""
import os,sys,json,pathlib,re,urllib.parse
os.environ['DNCP_OUTPUT']='data/processed/paraguay_dncp_round2'
os.environ['DNCP_CURL']='1';os.environ['DNCP_MANIFEST']='acquisition_recovery.json'
from dncp_pilot_fetch import Fetcher,OUT,ROOT,Parser
old=ROOT/'data/processed/paraguay_dncp_pilot'
cases=json.loads((old/'pilot_discovery.json').read_text())['cases']
path=OUT/'recovery.json';results=json.loads(path.read_text()) if path.exists() else {}
f=Fetcher()
for case in cases:
 ident=case['procurement_id']
 if sys.argv[1:] and ident not in sys.argv[1:]:continue
 result=results.setdefault(ident,{'order_download_links':[],'listing_candidates':[],'verification_sources':[],'downloaded':[]})
 for label in ['document_listing','order_listing']:
  a=Parser();a.feed((old/case['sources'][label]['path']).read_text())
  if label=='order_listing':result['order_download_links']=[l['href'] for l in a.links if 'download' in l['href']]
  for row in a.rows:
   if len(row)<3:continue
   # Candidate only: not adjudication notifications or contract notifications.
   if re.search(r'orden.?de.?compra|acuse.*orden|pedido|notifica.*orden',row[2]['text'],re.I):
    links=[l['href'] for c in row for l in c['links'] if 'download' in l['href']]
    for link in links[:1]:
     result['listing_candidates'].append(link)
     try:p=f.fetch(link,'document');result['downloaded'].append({'role':'order_candidate','url':urllib.parse.urljoin('https://www.contrataciones.gov.py',link),'path':str(p.relative_to(OUT))})
     except RuntimeError:result.setdefault('errors',[]).append('candidate_download_failed')
 slug=case['contract_slug'];u=f'https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/{slug}/verificaciones.html'
 try:
  a,p=f.html(u);result['verification_sources']=[{'url':u,'path':str(p.relative_to(OUT)),'rows':a.rows,'links':a.links}]
  docs=[l for l in a.links if 'download' in l['href']]
  for link in docs[:1]:
   q=f.fetch(link['href'],'document');result['downloaded'].append({'role':'verification_candidate','url':urllib.parse.urljoin(u,link['href']),'path':str(q.relative_to(OUT))})
 except RuntimeError:result.setdefault('errors',[]).append('verification_fetch_failed')
 result['checked']=True;path.write_text(json.dumps(results,ensure_ascii=False,indent=2))
 print('RECHECK',ident,'public order links',len(result['order_download_links']),'candidate files',len(result['listing_candidates']),'downloads',len(result['downloaded']),flush=True)
