import os
"""Export a tiny research-field candidate table, without source free text or party data."""
import json,pathlib
import duckdb
from audit_datasets import q
OUT=pathlib.Path(os.environ.get('DEALPROOF_AUDIT_OUT', pathlib.Path(__file__).resolve().parents[1]/'data/processed/feasibility'))
c=duckdb.connect(str(OUT/'audit.duckdb'),read_only=True); c.execute("SET memory_limit='1GB'"); c.execute('SET threads=2')
# All raw descriptions remain local. Only whitelisted object categories are emitted.
def category(text):
 t=(text or '').lower()
 for needles,label in [(['papel','resma'],'paper'),(['computador','portátil','portatil','laptop'],'computer'),(['impresora','tóner','toner','cartucho'],'printer/supply'),(['combustible','gasolina','diesel','diésel'],'fuel'),(['alimento','arroz','leche','alimentici'],'food'),(['medicamento','acetaminof','tableta','cápsula','capsula'],'medical supply'),(['llanta','neumático','neumatico'],'tyre'),(['silla','escritorio','mueble'],'furniture'),(['bolígrafo','boligrafo','lapiz','lápiz','cuaderno'],'stationery'),(['aseo','jabón','jabon','detergente'],'cleaning supply'),(['camisa','uniforme','pantalón','pantalon'],'clothing')]:
  if any(x in t for x in needles): return label
 return None
ids=[r[0] for r in c.execute('''SELECT r."Identificador del Contrato" FROM goods_receipts r GROUP BY 1 HAVING count(*) BETWEEN 1 AND 10000 ORDER BY count(*) DESC,1 LIMIT 150''').fetchall()]
cases=[]
for id in ids:
 a=c.execute('''SELECT "Tipo de Contrato","Proceso de Compra","Fecha de Inicio del Contrato","Fecha de Fin del Contrato","URLProceso" FROM contracts WHERE "ID Contrato"=?''',[id]).fetchone()
 cur=c.execute('''SELECT * FROM goods_receipts WHERE "Identificador del Contrato"=? ORDER BY "Referencia de articulos","Fecha Creacion"''',[id]); cols=[x[0] for x in cur.description]; rows=[dict(zip(cols,r)) for r in cur.fetchall()]
 def positive(row):
  try: return float((row['Cantidad Recibida'] or '').replace(',',''))>0
  except ValueError: return False
 ranked=sorted(rows,key=lambda r:(r['Estado del contrato']!='Confirmado',r['Fecha de Entrega Esperada'] is None,r['Fecha de Entrega Real'] is None,int(r['source_record'])))
 chosen=next((r for r in ranked if category(r['Descripción']) and positive(r)),None)
 if not chosen: continue
 item=chosen['Referencia de articulos']; same=[r for r in rows if r['Referencia de articulos']==item]
 # Item IDs can be free text: emit only a hash and use local source record as locator.
 itemhash=__import__('hashlib').sha256((item or '').encode()).hexdigest()[:12]
 fields=['Cantidad adjudicada','Cantidad planeada','Cantidad Recibida','Cantidad por Recibir','Fecha de Entrega Esperada','Fecha de Entrega Real','Fecha Creacion','Estado del contrato']
 allowed_units={'UN','UNIDAD','Unidad','Unidades','unidad','unidades','KG','kg','GL','Galón','Litro','LITRO','Kilogramo','Caja','caja','Paquete','paquete','RESMA','Resma','Par','PAR','Each','EA'}
 unit=chosen['Unidad']; safeunit=unit if unit in allowed_units or __import__('re').fullmatch(r'NXTWY\.UMT\.[0-9]+',unit or '') else 'see local source (not normalized)'
 modifications=c.execute('''SELECT count(*),count(DISTINCT "Identificador modificacion"),count(*) FILTER(WHERE "Fecha de aprobacion" IS NOT NULL) FROM modifications WHERE "ID Contrato"=?''',[id]).fetchone()
 record=chosen['source_record']
 cases.append({'agreement_id':id,'contract_type':a[0],'process_id':a[1],'contract_start':a[2],'contract_end':a[3],'process_url':a[4],'item_reference_hash':itemhash,'item_category':category(chosen['Descripción']),'unit':safeunit,'receipt_rows_for_agreement':len(rows),'rows_for_this_item':len(same),'distinct_received_values_for_item':sorted(set(str(r['Cantidad Recibida']) for r in same)), 'execution_logical_record':record,'example_fields':{k:chosen[k] for k in fields},'modification_rows':modifications[0],'distinct_modification_ids':modifications[1],'modification_rows_with_approval_date':modifications[2],'independent_obligation_verified':False,'physical_receipt_event_verified':False})
 if len(cases)>=12: break
(OUT/'redacted_cases.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2,default=str)); print(json.dumps(cases,ensure_ascii=False,indent=2,default=str))
c.close()
