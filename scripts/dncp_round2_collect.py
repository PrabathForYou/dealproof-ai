"""Bounded second DNCP cohort. Content review is separate from discovery."""
import os,sys,json,re,time,urllib.parse
os.environ.setdefault('DNCP_OUTPUT','data/processed/paraguay_dncp_round2')
os.environ.setdefault('DNCP_CURL','1')
from dncp_pilot_fetch import OUT,Fetcher,Parser
BASE='https://www.contrataciones.gov.py'
SEEDS=[
 ('476210','electronics','1f0b8ae4-d169-608a-b524-194a4a4955ff'),
 ('461580','electronics','1f052902-cacf-6f5c-99bd-a7f9ac81406e'),
 ('449122','electronics','1efa66a2-69c2-6872-8051-d5cdac2b57a2'),
 ('442808','electronics','1efae511-f4d3-637e-b58b-f901f0a80ec7'),
 ('454332','electronics','1efa782b-ce6f-691a-9ceb-f9bdec2dbd9f'),
 ('455751','electronics','1ef96eeb-bd78-6d86-8b79-e91647f25c8d'),
 ('470966','electronics','1f04dddd-ddca-61a4-9f62-df1e9b3d811c'),
 ('478758','food','1f126be5-5309-6f6c-b6b3-e9b0c13d6f7c'),
 ('435129','food','435129-grupo-altair-14'),
 ('441142','animal food','1ef32edd-f240-605e-8d05-599cc6878650'),
 ('465695','food','1f0b6728-65f4-6b22-8e1d-d51ab8b780cd'),
 ('437972','medicines','437972-index-s-a-c-i-36'),
 ('479731','medicines','1f19ffad-0b4e-6a84-b736-4d6fd33aeb34'),
 ('438811','construction materials','438811-felix-david-martinez-cespedes-1'),
 ('445025','furniture','1ef8ff3c-ef75-697a-9344-5772b0420e65'),
 ('468999','furniture','1f0c61db-120e-63f6-974f-e18fb85a744c'),
 ('464539','furniture/equipment','1f0a0775-c212-635a-ba97-0f6d77a71c8e'),
 ('459833','office equipment','1efff4a9-22fa-67ba-979e-c5619d24da7b'),
 ('455130','furniture','0cea3dd0-30ce-40d2-86f2-a8a0c81d5fad'),
 ('456404','furniture','AWARD:1ef9c6f4-21ff-65ec-b286-b1ec88c5ae7b')]

def collect(ident,category,slug):
 os.environ['DNCP_MANIFEST']='acquisition_'+ident+'.json';f=Fetcher()
 dest=OUT/'cases'/f'{ident}.json';dest.parent.mkdir(exist_ok=True)
 case=json.loads(dest.read_text()) if dest.exists() else {'procurement_id':ident,'category':category,'sources':{},'documents':[],'issues':[]}
 def save():dest.write_text(json.dumps(case,ensure_ascii=False,indent=2))
 def page(label,url):
  try:
   a,p=f.html(url);case['sources'][label]={'url':urllib.parse.urljoin(BASE,url),'path':str(p.relative_to(OUT)),'rows':a.rows,'links':a.links};save();return a
  except RuntimeError:case['issues'].append({'stage':label,'url':url,'error':'fetch_failed'});save();return None
 def download(role,url,source):
  url=urllib.parse.urljoin(BASE,url)
  if any(x['url']==url for x in case['documents']):return
  if sum(p.stat().st_size for p in (OUT/'documents').glob('*'))>300*1024**2:raise RuntimeError('Global round2 PDF byte budget reached')
  try:
   p=f.fetch(url,'document');case['documents'].append({'role':role,'url':url,'path':str(p.relative_to(OUT)),'listing_url':source,'content_review':'not_reviewed'});save()
  except RuntimeError:case['issues'].append({'stage':'document','url':url,'error':'fetch_failed'});save()
 if slug.startswith('AWARD:'):
  award=slug.split(':')[1];a=page('award',f'/licitaciones/adjudicacion/{award}/resumen-adjudicacion.html')
  links=[l['href'] for l in a.links if '/contrato/' in l['href']] if a else []
  if not links:
   b=page('awarded_suppliers',f'/licitaciones/adjudicacion/{award}/proveedores-adjudicados.html');links=[l['href'] for l in b.links if '/contrato/' in l['href']] if b else []
  if not links:case['issues'].append({'stage':'resolve_contract','error':'no_contract_link'});save();return
  slug=links[0].split('/contrato/')[1].split('.html')[0]
 case['contract_slug']=slug;case['contract_url']=BASE+f'/licitaciones/adjudicacion/contrato/{slug}.html';save()
 main=page('contract',case['contract_url'])
 if not main:return
 docsurl=next((x['href'] for x in main.links if x['href'].endswith('/documentos.html')),f'/contrato/{slug}/documentos.html')
 docs=page('documents',docsurl)
 counts={}
 if docs:
  for row in docs.rows:
   if len(row)<3:continue
   typ=row[0]['text'].lower();name=row[2]['text'].lower();links=[l['href'] for c in row for l in c['links'] if 'download' in l['href']]
   if not links:continue
   role=None
   if re.search(r'orden.?de.?compra|acuse|pedido|notifica.*orden',name):role='order_or_ack_candidate'
   elif re.search(r'contrato',typ) and not re.search(r'resolu|jura|cdp|notifica|adjudica',name):role='contract_candidate'
   elif re.search(r'adenda|convenio|prorroga|prórroga',typ+' '+name):role='amendment_candidate'
   if role and counts.get(role,0)<(1 if role=='contract_candidate' else 2):download(role,links[0],urllib.parse.urljoin(BASE,docsurl));counts[role]=counts.get(role,0)+1
 ordersurl=next((x['href'] for x in main.links if 'ordenes' in x['href']),f'/licitaciones/adjudicacion/contrato/{slug}/ordenes-compra.html')
 orders=page('orders',ordersurl);ind=[]
 if orders:
  allind=list(dict.fromkeys(l['href'] for l in orders.links if 'entregables.html' in l['href']))
  case['order_links_seen']=len(allind);case['order_links_not_inspected']=max(0,len(allind)-2)
  ind=allind[:1]+allind[-1:] if len(allind)>1 else allind
  for l in orders.links:
   if 'download' in l['href'] and sum(x['role']=='order_or_ack_candidate' for x in case['documents'])<2:download('order_or_ack_candidate',l['href'],urllib.parse.urljoin(BASE,ordersurl))
 ind.append(f'/licitaciones/adjudicacion/contrato/{slug}/entregables.html')
 for i,u in enumerate(dict.fromkeys(ind)):
  a=page('indicators_'+str(i),u)
  if not a:continue
  for row in a.rows:
   links=[l['href'] for c in row for l in c['links'] if 'download' in l['href']]
   if links and sum(x['role']=='receipt_candidate' for x in case['documents'])<2:download('receipt_candidate',links[0],urllib.parse.urljoin(BASE,u))
 # Actual verification content may contain notices, but a tab title is not a notice.
 v=next((x['href'] for x in main.links if x['href'].endswith('/verificaciones.html')),None)
 if v:page('verifications',v)
 m=next((x['href'] for x in main.links if 'modificaciones-contrato' in x['href']),None)
 if m:page('modifications',m)
 case['discovery_complete_with_bounds']=True;save()
 print('DISCOVERED',ident,category,'PDFs',len(case['documents']),'order links',case.get('order_links_seen',0),flush=True)

if __name__=='__main__':
 wanted=sys.argv[1:]
 for row in SEEDS:
  if not wanted or row[0] in wanted:collect(*row)
