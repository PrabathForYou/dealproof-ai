"""Additional aggregate feasibility evidence; no labels or original obligations inferred.
Only aggregate numbers and whitelisted category summaries leave local text tables.
"""
import datetime as dt
import hashlib
import json
import os
import pathlib
import duckdb
from audit_datasets import q, blank
from profile_feasibility_helpers import parsed_date
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = pathlib.Path(os.environ.get('DEALPROOF_AUDIT_OUT', ROOT/'data/processed/feasibility_current'))
c = duckdb.connect(str(OUT/'audit.duckdb'), read_only=True)
c.execute("SET memory_limit='1GB'")
c.execute('SET threads=2')
R = {'checked_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(), 'queries':{}}
def run(name, sql):
 cur=c.execute(sql)
 cols=[d[0] for d in cur.description]
 R['queries'][name]={'sql':sql,'results':[dict(zip(cols,r)) for r in cur.fetchall()]}
 (OUT/'complete_analysis.json').write_text(json.dumps(R,ensure_ascii=False,indent=2,default=str))
def num(col):
 # Sensitivity calculation only, verified syntactic comma groups separately.
 return f"try_cast(replace({q(col)},',','') AS DECIMAL(30,6))"
run('contract_duplicate_keys', '''SELECT count(*) AS repeated_ids,sum(n-1) AS excess_rows,count(*) FILTER(WHERE types>1) AS conflicting_types,count(*) FILTER(WHERE purposes>1) AS conflicting_purposes FROM (SELECT "ID Contrato",count(*) n,count(DISTINCT "Tipo de Contrato") types,count(DISTINCT "Objeto del Contrato") purposes FROM contracts GROUP BY 1 HAVING count(*)>1)''')
cols=[r[0] for r in c.execute('DESCRIBE contracts').fetchall() if r[0]!='source_record']
run('contract_selected_content_duplicates', 'SELECT sum(n-1) AS repeated_excess FROM (SELECT count(*) n FROM contracts GROUP BY '+','.join(map(q,cols))+')')
run('contract_text_and_party_coverage','SELECT count(*) AS rows,'+','.join(f'count(*) FILTER(WHERE {blank(col)}) AS {q(col+" missing")}' for col in ['Objeto del Contrato','Descripcion del Proceso','Condiciones de Entrega','Codigo Proveedor','Codigo Entidad'])+' FROM contracts')
run('goods_contract_statuses','''SELECT "Estado Contrato",count(DISTINCT "ID Contrato") AS agreements FROM contracts SEMI JOIN goods USING("ID Contrato") GROUP BY 1 ORDER BY 2 DESC''')
run('goods_with_receipts_types','''SELECT "Tipo de Contrato",count(DISTINCT "ID Contrato") AS agreements FROM contracts WHERE "ID Contrato" IN (SELECT DISTINCT "Identificador del Contrato" FROM goods_receipts) GROUP BY 1''')
run('receipt_item_units', '''SELECT count(*) AS agreement_item_refs,count(*) FILTER(WHERE units>1) AS multiple_units,count(*) FILTER(WHERE awarded>1) AS multiple_awarded_values,count(*) FILTER(WHERE received>1) AS multiple_received_values FROM (SELECT "Identificador del Contrato","Referencia de articulos",count(DISTINCT "Unidad") units,count(DISTINCT "Cantidad adjudicada") awarded,count(DISTINCT "Cantidad Recibida") received FROM goods_receipts GROUP BY 1,2)''')
good=f'''"Estado del contrato"='Confirmado' AND NOT {blank('Descripción')} AND NOT {blank('Referencia de articulos')} AND NOT {blank('Unidad')} AND {num('Cantidad adjudicada')}>0 AND {num('Cantidad Recibida')}>0 AND {parsed_date('Fecha de Entrega Esperada')} IS NOT NULL AND {parsed_date('Fecha de Entrega Real')} IS NOT NULL'''
run('screening_funnel',f'''SELECT count(*) AS rows,count(DISTINCT "Identificador del Contrato") AS agreements,count(DISTINCT ("Identificador del Contrato","Referencia de articulos")) AS item_ref_groups FROM goods_receipts WHERE {good}''')
for label,condition in [('equal_quantity',f"{num('Cantidad Recibida')}={num('Cantidad adjudicada')}"),('partial_quantity',f"{num('Cantidad Recibida')}<{num('Cantidad adjudicada')}"),('over_quantity',f"{num('Cantidad Recibida')}>{num('Cantidad adjudicada')}")]:
 run('candidate_'+label,f'''SELECT count(*) AS rows,count(DISTINCT "Identificador del Contrato") AS agreements,count(DISTINCT ("Identificador del Contrato","Referencia de articulos")) AS item_ref_groups FROM goods_receipts WHERE {good} AND {condition}''')
run('hard_negative_opportunity','''SELECT count(*) AS agreements_with_multiple_described_refs FROM (SELECT "Identificador del Contrato" FROM goods_receipts WHERE NOT '''+blank('Descripción')+''' AND "Estado del contrato"='Confirmado' GROUP BY 1 HAVING count(DISTINCT "Referencia de articulos")>1)''')
run('goods_amendment_status', '''SELECT "Estado modificacion",count(*) AS rows,count(DISTINCT "ID Contrato") AS agreements,count(*) FILTER(WHERE "Fecha de aprobacion" IS NOT NULL) AS with_approval_date,count(*) FILTER(WHERE try_cast("Dias extendidos" AS DOUBLE)>0) AS positive_extended_days FROM modifications WHERE "ID Contrato" IN (SELECT DISTINCT "Identificador del Contrato" FROM goods_receipts) GROUP BY 1 ORDER BY 2 DESC''')
run('goods_addition_types', '''SELECT "Tipo",count(*) AS rows,count(DISTINCT "ID_Contrato") AS agreements FROM additions WHERE "ID_Contrato" IN (SELECT DISTINCT "Identificador del Contrato" FROM goods_receipts) GROUP BY 1 ORDER BY 2 DESC''')
run('goods_amendment_overlap', '''SELECT count(*) AS addition_rows,count(DISTINCT "ID_Contrato") AS agreements,count(*) FILTER(WHERE EXISTS(SELECT 1 FROM modifications m WHERE m."ID Contrato"=a."ID_Contrato" AND m."Identificador modificacion"=a."Identificador")) AS shared_modification_rows FROM additions a WHERE "ID_Contrato" IN (SELECT DISTINCT "Identificador del Contrato" FROM goods_receipts)''')
run('process_direct_match','''SELECT count(*) AS rows,count(DISTINCT "ID Contrato") AS agreements FROM processes p WHERE EXISTS(SELECT 1 FROM contracts a WHERE a."ID Contrato"=p."ID Contrato")''')
run('goods_missing_receipts','''SELECT count(*) AS agreements_without_receipt_match FROM goods g WHERE NOT EXISTS(SELECT 1 FROM goods_receipts r WHERE g."ID Contrato"=r."Identificador del Contrato")''')
# Existing redacted case extraction used only whitelisted item keyword categories.
cases=json.loads((OUT/'redacted_cases.json').read_text())
category_groups=[(['papel','resma'],'paper'),(['computador','portátil','portatil'],'computing equipment'),(['impresora','tóner','toner'],'printing supplies'),(['combustible','gasolina','diesel'],'fuel'),(['alimento','alimentici','mercado'],'food'),(['medicamento','médico','medico'],'medical supplies'),(['silla','mueble','mobiliario'],'furniture'),(['papeler','útiles','utiles'],'stationery'),(['aseo','limpieza'],'cleaning supplies'),(['uniforme','vestuario','dotación','dotacion'],'clothing/equipment')]
for case in cases:
 cid=case['agreement_id']
 contract=c.execute('''SELECT source_record,"Objeto del Contrato","Descripcion del Proceso","Codigo Proveedor","Codigo Entidad" FROM contracts WHERE "ID Contrato"=? ORDER BY source_record LIMIT 1''',[cid]).fetchone()
 text=' '.join(x or '' for x in contract[1:3]).lower()
 case['contract_source_record']=contract[0]
 case['purpose_keyword_categories']=[label for words,label in category_groups if any(w in text for w in words)]
 case['purpose_summary_method']='keyword screen of contract purpose/process description, not verified obligation text'
 case['party_codes_present']={label: bool(value and value.strip() and value.strip().lower() not in {'no definido','no especificado','n/a','null'}) for label,value in [('supplier',contract[3]),('buyer',contract[4])]}
 case['party_pseudonyms']={label: hashlib.sha256((value or '').encode()).hexdigest()[:12] if case['party_codes_present'][label] else None for label,value in [('supplier',contract[3]),('buyer',contract[4])]}
 case['required_quantity']='unknown: independent original source not reviewed'
 case['candidate_obligation_status']='insufficient evidence; execution totals alone cannot establish obligation status'
 cur=c.execute('''SELECT source_record,"Identificador modificacion","Estado modificacion","Fecha de aprobacion","Fecha inicio entrega","Fecha fin entrega","Dias extendidos" FROM modifications WHERE "ID Contrato"=? ORDER BY source_record''',[cid])
 case['modification_records']=[dict(zip([d[0] for d in cur.description],r)) for r in cur.fetchall()]
 case['addition_rows']=c.execute('SELECT count(*) FROM additions WHERE "ID_Contrato"=?',[cid]).fetchone()[0]
 case['missing_or_uncertain']=['original item schedule and deadline','unit code meaning/compatibility','distinct accepted receipt identity','snapshot ordering and availability time','amendment completeness and item scope']
(OUT/'extended_cases.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2,default=str))
assert len(cases)>=10, 'Fewer than ten redacted candidate agreements found'
print('Saved aggregate analyses and',len(cases),'partially usable candidates; zero verified original obligations or gold labels.')
c.close()
