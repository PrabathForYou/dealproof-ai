import os
"""Check audit arithmetic, redacted case provenance and final source stat consistency."""
import datetime as dt,hashlib,json,pathlib,os
import duckdb
from profile_feasibility_helpers import parsed_date
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=pathlib.Path(os.environ.get('DEALPROOF_AUDIT_OUT', ROOT/'data/processed/feasibility'))
c=duckdb.connect(str(OUT/'audit.duckdb'),read_only=True); c.execute("SET memory_limit='1GB'"); c.execute('SET threads=2')
a=json.loads((OUT/'audit_summary.json').read_text()); profiles=json.loads((OUT/'profiles.json').read_text())['queries']; cases=json.loads((OUT/'redacted_cases.json').read_text()); checks=[]
for name,d in a['datasets'].items():
 assert c.execute('SELECT count(*) FROM '+name).fetchone()[0]==d['rows']; checks.append(name+' table count')
 file=pathlib.Path(os.environ['DEALPROOF_DATA_DIR'])/(name+'.csv'); st=file.stat(); assert st.st_size==d['bytes']; assert dt.datetime.fromtimestamp(st.st_mtime,dt.timezone.utc).isoformat()==d['mtime_utc']; checks.append(name+' final source size/mtime')
for label,table in [('receipts','receipts'),('goods_receipts','goods_receipts')]:
 n=c.execute('SELECT count(*) FROM '+table).fetchone()[0]
 for suffix in ['False','True']:
  r=profiles[label+'_duplicates_'+suffix]['results'][0]; assert r['distinct_groups']+r['repeated_excess']==n
 checks.append(label+' repetition arithmetic')
for case in cases:
 row=c.execute('''SELECT "Identificador del Contrato","Referencia de articulos","Cantidad Recibida","Fecha de Entrega Esperada","Fecha de Entrega Real","Estado del contrato" FROM execution WHERE source_record=?''',[case['execution_logical_record']]).fetchall(); assert len(row)==1
 r=row[0]; assert r[0]==case['agreement_id']; assert hashlib.sha256((r[1] or '').encode()).hexdigest()[:12]==case['item_reference_hash']
 for i,key in enumerate(['Cantidad Recibida','Fecha de Entrega Esperada','Fecha de Entrega Real','Estado del contrato'],2): assert r[i]==case['example_fields'][key]
 assert not case['independent_obligation_verified'] and not case['physical_receipt_event_verified']
checks.append('all redacted case locators and reported fields')
quality={}
for table,cols in [('receipts',['Fecha de Entrega Esperada','Fecha de Entrega Real']),('contracts',['Fecha de Inicio del Contrato','Fecha de Fin del Contrato']),('modifications',['Fecha inicio entrega','Fecha fin entrega'])]:
 for col in cols:
  d=parsed_date(col); row=c.execute(f'''SELECT count(*) FILTER(WHERE year({d})<2000),count(*) FILTER(WHERE year({d})>2100) FROM {table}''').fetchone(); quality[table+'_'+col]={'before_2000_review_flag':row[0],'after_2100_review_flag':row[1]}
quality['cancelled_modifications_with_approval_date']=c.execute('''SELECT count(*) FROM modifications WHERE "Estado modificacion"='Cancelado' AND "Fecha de aprobacion" IS NOT NULL''').fetchone()[0]
quality['matched_goods_cancelled_modifications_with_approval_date']=c.execute('''SELECT count(*) FROM modifications WHERE "Estado modificacion"='Cancelado' AND "Fecha de aprobacion" IS NOT NULL AND "ID Contrato" IN(SELECT DISTINCT "Identificador del Contrato" FROM goods_receipts)''').fetchone()[0]
result={'checked_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'passed':checks,'review_flags_not_auto_exclusions':quality}
(OUT/'verification.json').write_text(json.dumps(result,indent=2)); print(json.dumps(result,indent=2)); c.close()
