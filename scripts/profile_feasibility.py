import os
"""Aggregate feasibility checks over the minimized local DuckDB audit tables."""
import datetime as dt, json, pathlib
import duckdb
from audit_datasets import q, blank
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=pathlib.Path(os.environ.get('DEALPROOF_AUDIT_OUT', ROOT/'data/processed/feasibility'))
c=duckdb.connect(str(OUT/'audit.duckdb')); c.execute("SET memory_limit='1GB'"); c.execute('SET threads=2'); c.execute("SET max_temp_directory_size='16GB'"); c.execute('SET temp_directory=?',[str(OUT/'tmp')])
R={'queried_at':dt.datetime.now(dt.timezone.utc).isoformat(),'queries':{}}
def run(label,sql):
 cur=c.execute(sql); keys=[d[0] for d in cur.description]; data=[dict(zip(keys,row)) for row in cur.fetchall()]; R['queries'][label]={'sql':sql,'results':data}; (OUT/'profiles.json').write_text(json.dumps(R,ensure_ascii=False,indent=2,default=str)); print(label+': '+json.dumps(data,ensure_ascii=False,default=str),flush=True); return data

def distribution(table,col,where='true',limit=50):
 return run(table+'_'+col+'_'+where, f'SELECT {q(col)},count(*) AS rows FROM {table} WHERE {where} GROUP BY 1 ORDER BY 2 DESC LIMIT {limit}')
def date(col):
 return f"coalesce(try_strptime({q(col)}, '%m/%d/%Y %I:%M:%S %p'), try_strptime({q(col)}, '%m/%d/%Y'), try_cast({q(col)} AS TIMESTAMP))"
def numeric(col): return f'try_cast({q(col)} AS DOUBLE)'
for table,col in [('contracts','Tipo de Contrato'),('contracts','Estado Contrato'),('execution','Tipo de Ejecucion'),('execution','Estado del contrato'),('modifications','Estado modificacion'),('additions','Tipo')]: distribution(table,col)
c.execute('CREATE OR REPLACE VIEW goods AS SELECT DISTINCT "ID Contrato" FROM contracts WHERE lower(trim("Tipo de Contrato")) IN (\'suministros\',\'compraventa\')')
c.execute('CREATE OR REPLACE VIEW receipts AS SELECT * FROM execution WHERE "Tipo de Ejecucion"=\'Recepción de artículos\'')
c.execute('CREATE OR REPLACE VIEW goods_receipts AS SELECT * FROM receipts SEMI JOIN goods ON receipts."Identificador del Contrato"=goods."ID Contrato"')
run('cohorts', '''SELECT 'contracts' AS cohort,count(*) AS rows,count(DISTINCT "ID Contrato") AS contracts FROM contracts UNION ALL SELECT 'goods',count(*),count(DISTINCT "ID Contrato") FROM goods UNION ALL SELECT 'all_receipts',count(*),count(DISTINCT "Identificador del Contrato") FROM receipts UNION ALL SELECT 'matched_goods_receipts',count(*),count(DISTINCT "Identificador del Contrato") FROM goods_receipts''')
for table,key in [('execution','Identificador del Contrato'),('receipts','Identificador del Contrato'),('modifications','ID Contrato'),('additions','ID_Contrato')]:
 run('overlap_'+table,f'''SELECT count(*) AS rows,count(DISTINCT t.{q(key)}) AS agreements, count(*) FILTER(WHERE EXISTS(SELECT 1 FROM contracts a WHERE a."ID Contrato"=t.{q(key)})) AS matched_rows, count(DISTINCT t.{q(key)}) FILTER(WHERE EXISTS(SELECT 1 FROM contracts a WHERE a."ID Contrato"=t.{q(key)})) AS matched_agreements, count(*) FILTER(WHERE EXISTS(SELECT 1 FROM goods a WHERE a."ID Contrato"=t.{q(key)})) AS goods_rows FROM {table} t''')
for a,b,label in [('ID Contrato','ID Contrato','process_contract_id'),('ID del Proceso','Proceso de Compra','process_process_id')]:
 run(label,f'''SELECT count(*) AS process_rows,count(DISTINCT p.{q(a)}) AS distinct_keys,count(*) FILTER(WHERE EXISTS(SELECT 1 FROM contracts t WHERE t.{q(b)}=p.{q(a)})) AS matched_rows,count(DISTINCT p.{q(a)}) FILTER(WHERE EXISTS(SELECT 1 FROM contracts t WHERE t.{q(b)}=p.{q(a)})) AS matched_keys FROM processes p''')
for table,key in [('contracts','ID Contrato'),('execution','Identificador del Contrato'),('processes','ID Contrato'),('processes','ID del Proceso')]:
 run('namespace_'+table+'_'+key,f'''SELECT regexp_extract({q(key)}, '^([A-Za-z0-9]+[.][A-Za-z]+)',1) AS prefix,count(*) AS rows FROM {table} GROUP BY 1 ORDER BY 2 DESC LIMIT 10''')
for table in ['receipts','goods_receipts']:
 distribution(table,'Estado del contrato'); distribution(table,'Unidad')
 cols=['Referencia de articulos','Descripción','Unidad','Cantidad adjudicada','Cantidad planeada','Cantidad Recibida','Cantidad por Recibir','Fecha de Entrega Esperada','Fecha de Entrega Real','Fecha Creacion']
 run(table+'_coverage','SELECT count(*) AS rows, '+', '.join(f'count(*) FILTER(WHERE {blank(col)}) AS {q(col+" missing")}' for col in cols)+f' FROM {table}')
 for col in ['Cantidad adjudicada','Cantidad planeada','Cantidad Recibida','Cantidad por Recibir']:
  n=numeric(col); run(table+'_'+col,f'SELECT count(*) FILTER(WHERE NOT {blank(col)} AND {n} IS NULL) AS nonnumeric, count(*) FILTER(WHERE {n}=0) AS zero,count(*) FILTER(WHERE {n}<0) AS negative,count(*) FILTER(WHERE {n}>0) AS positive,min({n}) AS minimum,max({n}) AS maximum FROM {table}')
 for col in ['Fecha de Entrega Esperada','Fecha de Entrega Real','Fecha Creacion']:
  d=date(col); run(table+'_'+col,f'SELECT count(*) FILTER(WHERE NOT {blank(col)} AND {d} IS NULL) AS invalid, min({d}) AS minimum,max({d}) AS maximum FROM {table}')
 cols=[r[0] for r in c.execute('DESCRIBE execution').fetchall() if r[0]!='source_record']
 for except_date in [False,True]:
  selected=[x for x in cols if not(except_date and x=='Fecha Creacion')]; by=','.join(q(x) for x in selected)
  run(table+'_duplicates_'+str(except_date),f'SELECT count(*) AS distinct_groups,coalesce(sum(n-1),0) AS repeated_excess,count(*) FILTER(WHERE n>1) AS repeated_groups,coalesce(max(n),0) AS max_repeats FROM (SELECT count(*) AS n FROM {table} GROUP BY {by})')
 run(table+'_item_repetition','SELECT count(*) AS agreement_item_pairs,count(*) FILTER(WHERE n>1) AS multirow_items,count(*) FILTER(WHERE d>1) AS items_multiple_descriptions,count(*) FILTER(WHERE u>1) AS items_multiple_units FROM (SELECT "Identificador del Contrato","Referencia de articulos",count(*) n,count(DISTINCT "Descripción") d,count(DISTINCT "Unidad") u FROM '+table+' GROUP BY 1,2)')
 run(table+'_quantity_date_consistency',f'''SELECT count(*) FILTER(WHERE {numeric('Cantidad Recibida')}>{numeric('Cantidad adjudicada')}) AS received_gt_awarded,count(*) FILTER(WHERE abs({numeric('Cantidad Recibida')}+{numeric('Cantidad por Recibir')}-{numeric('Cantidad adjudicada')})>0.000001) AS received_plus_remaining_ne_awarded,count(*) FILTER(WHERE {numeric('Cantidad Recibida')}>0 AND {date('Fecha de Entrega Real')} IS NULL) AS positive_receipt_no_actual_date,count(*) FILTER(WHERE {date('Fecha de Entrega Real')}>{date('Fecha Creacion')}) AS actual_after_creation,count(*) FILTER(WHERE {date('Fecha de Entrega Esperada')}>{date('Fecha Creacion')}) AS expected_after_creation FROM {table}''')
 run(table+'_description_screen',f'''SELECT count(*) FILTER(WHERE length(trim("Descripción"))>=15 AND NOT {blank('Descripción')}) AS at_least_15_chars, count(*) FILTER(WHERE regexp_matches(lower("Descripción"),'^(no aplica|n/?a|sin descripci[oó]n|no definido|art[ií]culo|producto|item|[0-9]+)[ .]*$')) AS generic_or_numeric FROM {table}''')
for table in ['modifications','additions','processes']:
 columns=[r[0] for r in c.execute('DESCRIBE '+table).fetchall() if r[0]!='source_record']
 by=','.join(q(col) for col in columns)
 run(table+'_retained_content_repetition',f'SELECT count(*) AS distinct_groups,coalesce(sum(n-1),0) AS repeated_excess,count(*) FILTER(WHERE n>1) AS repeated_groups,coalesce(max(n),0) AS max_repeats FROM (SELECT count(*) AS n FROM {table} GROUP BY {by})')
run('modification_keys','''SELECT count(*) AS rows,count(DISTINCT "Identificador") AS record_ids,count(DISTINCT "Identificador modificacion") AS modification_ids,count(*)-count(DISTINCT "Identificador modificacion") AS modification_id_excess FROM modifications''')
run('addition_keys','''SELECT count(*) AS rows,count(DISTINCT "Identificador") AS record_ids,count(*)-count(DISTINCT "Identificador") AS identifier_excess FROM additions''')
for modkey in ['Identificador','Identificador modificacion']:
 run('addition_overlap_'+modkey,f'''SELECT count(*) AS addition_rows,count(*) FILTER(WHERE EXISTS(SELECT 1 FROM modifications m WHERE m.{q(modkey)}=a."Identificador")) AS id_matched_rows,count(*) FILTER(WHERE EXISTS(SELECT 1 FROM modifications m WHERE m.{q(modkey)}=a."Identificador" AND m."ID Contrato"=a."ID_Contrato")) AS id_and_contract_matched_rows FROM additions a''')
for col in ['Fecha de aprobacion','Fecha creacion','Fecha version','Fecha inicio entrega','Fecha fin entrega','Fecha de carga','Marca de tiempo CDC']:
 d=date(col); run('modifications_date_'+col,f'SELECT count(*) FILTER(WHERE {blank(col)}) AS missing,count(*) FILTER(WHERE NOT {blank(col)} AND {d} IS NULL) AS invalid,min({d}) AS minimum,max({d}) AS maximum FROM modifications')
run('modifications_scope','''SELECT count(*) FILTER(WHERE "ID Contrato" IN (SELECT "Identificador del Contrato" FROM goods_receipts)) AS matched_goods_receipt_rows,count(DISTINCT "ID Contrato") FILTER(WHERE "ID Contrato" IN (SELECT "Identificador del Contrato" FROM goods_receipts)) AS matched_goods_receipt_agreements,count(*) FILTER(WHERE try_cast("Dias extendidos" AS DOUBLE)>0) AS positive_extension_rows FROM modifications''')
for table,cols in [('contracts',['Fecha de Firma','Fecha de Inicio del Contrato','Fecha de Fin del Contrato','Ultima Actualizacion']),('processes',['Fecha de Publicacion del Proceso','Fecha de Ultima Publicación','Fecha Adjudicacion']),('additions',['FechaRegistro'])]:
 for col in cols:
  d=date(col); run(table+'_date_'+col,f'SELECT count(*) FILTER(WHERE {blank(col)}) AS missing,count(*) FILTER(WHERE NOT {blank(col)} AND {d} IS NULL) AS invalid,min({d}) AS minimum,max({d}) AS maximum FROM {table}')
print('Profiles complete',flush=True)
# A mechanical screening funnel, not proof of an independently sourced obligation.
run('goods_receipt_screening', f"""SELECT count(*) AS rows,
 count(*) FILTER(WHERE NOT {blank('Referencia de articulos')}) AS item_reference_present,
 count(*) FILTER(WHERE NOT {blank('Referencia de articulos')} AND NOT {blank('Descripción')}) AS reference_description,
 count(*) FILTER(WHERE NOT {blank('Referencia de articulos')} AND NOT {blank('Descripción')} AND NOT {blank('Unidad')} AND {numeric('Cantidad adjudicada')}>0 AND {numeric('Cantidad Recibida')}>=0) AS usable_numeric_fields,
 count(*) FILTER(WHERE NOT {blank('Referencia de articulos')} AND NOT {blank('Descripción')} AND NOT {blank('Unidad')} AND {numeric('Cantidad adjudicada')}>0 AND {numeric('Cantidad Recibida')}>=0 AND {date('Fecha de Entrega Esperada')} IS NOT NULL AND {date('Fecha de Entrega Real')} IS NOT NULL AND {date('Fecha Creacion')} IS NOT NULL) AS numeric_and_dates
 FROM goods_receipts""")
run('receipt_creation_date_concentration', f"SELECT cast({date('Fecha Creacion')} AS DATE) AS recorded_date,count(*) AS rows FROM receipts GROUP BY 1 ORDER BY 2 DESC LIMIT 10")
run('receipt_known_time_warning', f"SELECT count(*) FILTER(WHERE {date('Fecha de Entrega Real')} IS NOT NULL AND {date('Fecha Creacion')} IS NOT NULL AND {date('Fecha de Entrega Real')}<{date('Fecha Creacion')}) AS actual_before_record_creation,count(*) FILTER(WHERE {date('Fecha de Entrega Real')}={date('Fecha Creacion')}) AS same_actual_creation FROM receipts")
run('plan_identity', '''SELECT count(*) AS agreement_plan_pairs,count(*) FILTER(WHERE items>1) AS plans_multiple_item_refs,count(*) FILTER(WHERE created>1) AS plans_multiple_creation_times FROM (SELECT "Identificador del Contrato","Nombre del Plan",count(DISTINCT "Referencia de articulos") items,count(DISTINCT "Fecha Creacion") created FROM receipts GROUP BY 1,2)''')
run('modification_version_profile', '''SELECT count(*) FILTER(WHERE "Numero version" IS NULL) AS null_versions,count(*) FILTER(WHERE "Sustituto version" IS NULL) AS null_replacement,count(*) FILTER(WHERE "Version anterior del contrato" IS NULL) AS null_previous,count(*) FILTER(WHERE try_cast("Dias extendidos" AS DOUBLE) IS NULL AND "Dias extendidos" IS NOT NULL) AS invalid_extended_days FROM modifications''')
c.close()
