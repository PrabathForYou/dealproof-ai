"""Follow actual award/tender/PBC links; record the observed version, never infer history."""
import os,sys,json,urllib.parse
os.environ['DNCP_OUTPUT']='data/processed/paraguay_dncp_round2';os.environ['DNCP_CURL']='1'
from dncp_pilot_fetch import OUT,Fetcher
for ident in sys.argv[1:]:
 os.environ['DNCP_MANIFEST']='acquisition_plan_'+ident+'.json';f=Fetcher();c=json.load(open(OUT/'cases'/f'{ident}.json'));result={'id':ident,'pages':[]}
 def get(u):
  a,p=f.html(u);result['pages'].append({'url':urllib.parse.urljoin('https://www.contrataciones.gov.py',u),'path':str(p.relative_to(OUT)),'rows':a.rows,'links':a.links});(OUT/'metadata'/f'{ident}_plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));return a
 try:
  main=c['sources']['contract'];u=next(x['href'] for x in main['links'] if 'resumen-adjudicacion.html' in x['href']);award=get(u)
  u=next(x['href'] for x in award.links if '/convocatoria/' in x['href']);tender=get(u)
  u=next(x['href'] for x in tender.links if x['href'].endswith('/pliego.html'));pbc=get(u)
  u=next(x['href'] for x in pbc.links if 'suministros-requeridos' in x['href']);plan=get(u)
  print('PLAN',ident,'downloaded actual HTML section',flush=True)
 except (StopIteration,RuntimeError):
  result['unresolved']='navigation_or_retrieval_failed';(OUT/'metadata'/f'{ident}_plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print('PLAN',ident,'not recovered',flush=True)
