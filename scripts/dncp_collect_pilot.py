"""Targeted 11-agreement pilot. Listings are discovery only, not validated contents."""
import datetime as dt,json,re,urllib.parse
from dncp_pilot_fetch import Fetcher,OUT
BASE='https://www.contrataciones.gov.py'
SEEDS=[
 ('446434','construction materials','1ef880d3-81e5-6550-8b21-d3abd05a45b4'),
 ('444322','IT equipment','1efa11ae-69c6-609c-afed-497f81377ab4'),
 ('443814','furniture','1ef63a10-35f8-6a4a-8d3c-897f57cf29fd'),
 (None,'paper and office supplies','1efa7451-f9be-6d1a-bb87-9551624e98ca'),
 ('438570','cleaning supplies','438570-maria-elva-alderete-villarreal-3'),
 ('448478','uniforms','1ef63b94-b331-65a4-9079-21810733299d'),
 (None,'tyres','1ef4dbeb-d317-62d8-9d15-3345d4804c2a'),
 ('442150','fuel and lubricants','1ef2d86d-589f-6100-8752-dbf125057349'),
 (None,'food','1efa35bd-493c-62da-9908-25bb04a940d4'),
 ('441376','medicines','1ef7c6dd-ffdc-65c2-8244-9b8ba77cd7b3'),
 ('446987','fertiliser and agricultural lime','1ef80e62-9402-68de-a93f-47f85336f290')]
def run():
 f=Fetcher();saved=json.loads((OUT/'pilot_discovery.json').read_text()) if (OUT/'pilot_discovery.json').exists() else {}
 results=saved.get('cases',[]);existing={c['contract_slug'] for c in results};new_count=0
 import sys
 limit=int(sys.argv[sys.argv.index('--limit')+1]) if '--limit' in sys.argv else 11
 for seedid,category,slug in SEEDS:
  if slug in existing:continue
  if new_count>=limit:break
  new_count+=1
  case={'procurement_id':seedid,'category':category,'contract_slug':slug,'contract_url':BASE+'/licitaciones/adjudicacion/contrato/'+slug+'.html','documents':[],'sources':{},'issues':[],'receipt_rows_seen':0,'order_indicator_links_seen':0}
  def page(label,url):
   try:
    parser,p=f.html(url);case['sources'][label]={'url':urllib.parse.urljoin(BASE,url),'path':str(p.relative_to(OUT))};return parser,p
   except Exception as e:case['issues'].append({'stage':label,'error':type(e).__name__});return None,None
  def download(role,link,listing_url,row=None):
   url=urllib.parse.urljoin(BASE,link)
   if any(d['url']==url for d in case['documents']):return
   try:
    p=f.fetch(url,'document');case['documents'].append({'role':role,'url':url,'path':str(p.relative_to(OUT)),'listing_url':listing_url,'listing_row':row,'format':p.suffix,'content_verified':False})
   except Exception as e:case['issues'].append({'stage':'download_'+role,'url':url,'error':type(e).__name__})
  main,p=page('contract',case['contract_url'])
  if main:
   body=p.read_text(errors='replace');h1=re.search(r'<h1[^>]*>(.*?)</h1>',body,re.S|re.I);m=re.search(r'Licitaci[oó]n\s+(\d{6})',re.sub('<[^>]*>',' ',h1[1]) if h1 else '')
   if m:case['procurement_id']=m[1]
  docs_url=next((a['href'] for a in main.links if a['href'].endswith('/documentos.html')),BASE+'/contrato/'+slug+'/documentos.html') if main else BASE+'/contrato/'+slug+'/documentos.html'
  docs,dp=page('document_listing',docs_url)
  if docs:
   choices=[];case['document_listing_rows']=len(docs.rows)-1
   for i,row in enumerate(docs.rows):
    if len(row)<3:continue
    txt=' '.join(c['text'] for c in row).lower();dtype=row[0]['text'].lower();filetext=row[2]['text'].lower();links=[a for c in row for a in c['links'] if 'download' in a['href']]
    if not links:continue
    role=None
    if any(w in txt for w in ['adenda','ampliacion','ampliación','prorroga','prórroga','suspension','suspensión']):role='amendment_candidate'
    elif any(w in txt for w in ['orden-de-compra','orden de compra','orden_compra']):role='purchase_order_candidate'
    elif 'contrato' in dtype and not any(w in filetext for w in ['ddjj','resolu','jura','cdp','notificacion','notificación','adjudicacion','adjudicación']):role='signed_contract_candidate'
    if role:choices.append((role,0 if 'firmado' in txt else 1,i,links[0]['href']))
   counts={}
   for role,rank,i,link in sorted(choices,key=lambda v:(v[0],v[1],v[2])):
    if counts.get(role,0)>=2:continue
    download(role,link,urllib.parse.urljoin(BASE,docs_url),i);counts[role]=counts.get(role,0)+1
  orders_url=next((a['href'] for a in main.links if 'ordenes-compra.html' in a['href']),None) if main else None
  if not orders_url:orders_url=BASE+'/licitaciones/adjudicacion/contrato/'+slug+'/ordenes-compra.html'
  orders,op=page('order_listing',orders_url)
  indicators=[]
  if orders:
   links=list(dict.fromkeys(a['href'] for a in orders.links if 'entregables.html' in a['href']))
   case['order_indicator_links_seen']=len(links);case['unexamined_order_indicator_links']=max(0,len(links)-3)
   selected=links if len(links)<=3 else [links[0],links[1],links[-1]]
   indicators.extend(selected)
   for a in orders.links:
    if 'download' in a['href']:download('purchase_order_candidate',a['href'],urllib.parse.urljoin(BASE,orders_url))
  if main:
   indicators.extend(a['href'] for a in main.links if 'entregables.html' in a['href'] or 'indicadores-cumplimiento' in a['href'])
  # Also check contract-level indicators; some portals omit a link when empty.
  indicators.append(BASE+'/licitaciones/adjudicacion/contrato/'+slug+'/entregables.html')
  receipt_downloads=0
  for j,url in enumerate(dict.fromkeys(urllib.parse.urljoin(BASE,u) for u in indicators)):
   parser,ip=page('indicators_'+str(j),url)
   if not parser:continue
   records=[row for row in parser.rows if any('download' in a['href'] for cell in row for a in cell['links'])]
   case['receipt_rows_seen']+=len(records)
   case.setdefault('indicator_tables',[]).append({'url':url,'rows':records})
   for i,row in enumerate(records):
    if receipt_downloads>=4:continue
    a=next(a for cell in row for a in cell['links'] if 'download' in a['href'])
    before=len(case['documents']);download('receipt_candidate',a['href'],url,i);receipt_downloads+=len(case['documents'])>before
  results.append(case);(OUT/'pilot_discovery.json').write_text(json.dumps({'selected_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'selection':'purposive category-diverse public-search sample, not random; seed 446434 plus ten agreements','limits':'up to two candidate contracts/two amendments per agreement; first two and last order indicator tables when >3; at most four receipt PDFs per agreement; all omissions recorded','cases':results},ensure_ascii=False,indent=2))
  print('Collected',case['procurement_id'],category,'documents',len(case['documents']),'receipt listing rows',case['receipt_rows_seen'],'issues',len(case['issues']),flush=True)
if __name__=='__main__':run()
