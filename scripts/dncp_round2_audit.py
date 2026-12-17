"""Audit saved source bytes, coverage and explicitly reviewed feasibility tiers.

Tier assignments are documented assistant reviews, not automatically generated
relation labels or independently human-adjudicated gold annotations.
"""
import pathlib,json,hashlib,collections,re,subprocess,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'data/processed/paraguay_dncp_round2'
cases=[json.loads(f.read_text()) for f in sorted((OUT/'cases').glob('*.json'))]
assert len(cases)==20 and len({c['procurement_id'] for c in cases})==20
old=json.loads((ROOT/'data/processed/paraguay_dncp_pilot/pilot_discovery.json').read_text())['cases']
assert not ({c['procurement_id'] for c in cases}&{c['procurement_id'] for c in old})
by_url={}
for path in sorted(OUT.glob('acquisition*.json')):
 for record in json.loads(path.read_text()).values():
  previous=by_url.get(record['url'])
  if previous is None or record.get('path'):by_url[record['url']]=record

new_a={'461580'};new_b={'438811','454332','455751'}
old_b={'446434','444322','438570','448478','441376'}
tiers=[{'procurement_id':c['procurement_id'],'cohort':'additional20','tier':('A' if c['procurement_id'] in new_a else 'B' if c['procurement_id'] in new_b else 'C'),'review_status':'assistant_document_review_not_gold'} for c in cases]
tiers += [{'procurement_id':c['procurement_id'],'cohort':'previous11','tier':('B' if c['procurement_id'] in old_b else 'C'),'review_status':'previous_report_plus_order_recovery_not_gold'} for c in old]
assert len(tiers)==31
sources=[];parse_failures=[];total_pages=0;extracted_pages=0;whole_documents=0
for case in cases:
 ident=case['procurement_id'];main=case['sources'].get('contract');assert main
 body=(OUT/main['path']).read_text();h=re.search(r'<h1[^>]*>(.*?)</h1>',body,re.S);assert h
 assert ident in re.findall(r'\b\d{6}\b',re.sub('<[^>]*>',' ',h[1]))
 count=collections.Counter()
 for doc in case['documents']:
  path=OUT/doc['path'];record=by_url[doc['url']];data=path.read_bytes()
  assert len(data)==record['bytes'] and hashlib.sha256(data).hexdigest()==record['sha256']
  assert data.lstrip().startswith(b'%PDF')
  prefix={'contract_candidate':'C','receipt_candidate':'E','order_or_ack_candidate':'P','award_resolution':'R'}[doc['role']];count[prefix]+=1
  code=f'{ident}-{prefix}{count[prefix]}'
  info=subprocess.run(['pdfinfo',str(path)],capture_output=True,text=True)
  source={'code':code,'procurement_id':ident,'role':doc['role'],'url':doc['url'],'path':doc['path'],'sha256':record['sha256'],'bytes':len(data),'parseable':info.returncode==0}
  meta=OUT/'metadata'/f'{path.stem}_selected.json'
  if info.returncode:
   parse_failures.append(code);source['coverage']='unparseable; excluded'
  else:
   n=int(re.search(r'^Pages:\s+(\d+)',info.stdout,re.M)[1]);total_pages+=n
   result=json.loads(meta.read_text()) if meta.exists() else {'page_results':{}}
   assert all((OUT/v['text_path']).exists() for v in result['page_results'].values())
   done=sorted(int(x) for x in result['page_results']);extracted_pages+=len(done);whole_documents+=len(done)==n
   source.update(pages=n,extracted_pages=done,coverage=f'{len(done)} / {n}')
  sources.append(source)
  del data
recovery=json.loads((OUT/'recovery.json').read_text());assert len(recovery)==11 and all(v.get('checked') for v in recovery.values())
summary={
 'new_agreements':20,'previous_agreements':11,'total_agreements':31,
 'new_tiers':dict(collections.Counter(t['tier'] for t in tiers if t['cohort']=='additional20')),
 'previous_tiers':dict(collections.Counter(t['tier'] for t in tiers if t['cohort']=='previous11')),
 'combined_tiers':dict(collections.Counter(t['tier'] for t in tiers)),
 'registered_document_urls':len(sources),'distinct_registered_content_hashes':len({s['sha256'] for s in sources}),
 'registered_bytes':sum(s['bytes'] for s in sources),'parseable_pdfs':len(sources)-len(parse_failures),'parse_failure_sources':parse_failures,
 'parseable_pdf_pages':total_pages,'selected_pages_extracted':extracted_pages,'pdfs_all_pages_extracted':whole_documents,
 'unique_recorded_request_urls':len(by_url),'saved_case_fragment_pages':sum(len(c['sources']) for c in cases),
 'new_order_indicator_links_seen':sum(c.get('order_links_seen',0) for c in cases),
 'new_uninspected_order_indicator_links':sum(c.get('order_links_not_inspected',0) for c in cases),
 'previous_dossiers_rechecked':len(recovery),'new_previous_order_files':sum(len(v['downloaded']) for v in recovery.values()),
 'new_quantity_correspondences_reviewed':11,'previous_quantity_correspondences_reported':20,
 'new_verified_item_deadline_rules_with_trigger':4,'new_executed_amendments_verified':0,'previous_executed_amendment_documents':3,
 'verified_delay_notices':0,'gold_relation_labels':0,
 'deadline_example':{'signing':'2025-07-21','calendar_days':30,'elapsed_day_calculation':(datetime.date(2025,7,21)+datetime.timedelta(days=30)).isoformat(),'accepted':'2025-08-22'},
}
assert summary['combined_tiers']=={'C':22,'B':8,'A':1} or summary['combined_tiers']=={'C':22,'A':1,'B':8}
(OUT/'extended_feasibility_audit.json').write_text(json.dumps({'summary':summary,'tiers':tiers,'sources':sources},indent=2))
print(json.dumps(summary,indent=2))

report=ROOT/'docs/PARAGUAY_DNCP_EXTENDED_FEASIBILITY_REPORT.md'
if report.exists():
 text=report.read_text();marker='<!-- ROUND2_AUDIT -->';assert text.count(marker)==1
 lines=['','## Source and acquisition audit','',
 'Generated from saved manifests by `python3 scripts/dncp_round2_audit.py`. The 39 registered document URLs are separate from the previous pilot. Interrupted staging downloads are excluded. Extraction coverage is not a claim of reviewed accuracy.','',
 '| Measure | Observed count |','|---|---:|']
 for label,key in [('Registered PDF URLs','registered_document_urls'),('Distinct registered content hashes','distinct_registered_content_hashes'),('Registered bytes','registered_bytes'),('Parseable PDFs','parseable_pdfs'),('Pages in parseable PDFs','parseable_pdf_pages'),('Selected pages extracted','selected_pages_extracted'),('PDFs with all pages extracted','pdfs_all_pages_extracted'),('Unique recorded request URLs','unique_recorded_request_urls'),('Saved case HTML fragments','saved_case_fragment_pages'),('New order links seen','new_order_indicator_links_seen'),('New order links not inspected','new_uninspected_order_indicator_links')]:lines.append(f'| {label} | {summary[key]:,} |')
 lines.extend(['','Unparseable, excluded source: '+', '.join(parse_failures)+'. A successful HTTP response and PDF prefix alone did not establish parse integrity.',''])
 for case in cases:
  ident=case['procurement_id'];lines.extend([f"### {ident} — {case['category']}",''])
  if ident!='438811':lines.extend([f"[Official contract page]({case['contract_url']}).",''])
  lines.extend(['| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |','|---|---|---|---|'])
  selected=[s for s in sources if s['procurement_id']==ident]
  if not selected:lines.append('| — | No complete document retrieved and registered in this bounded collection | — | — |')
  for s in selected:lines.append(f"| {s['code']} | [Official file]({s['url']}) | {s['coverage']} | `{s['sha256'][:16]}` |")
  lines.append('')
 report.write_text(text.split(marker)[0]+marker+'\n'+'\n'.join(lines)+'\n')
