import os
"""Check quantity formatting and identifier namespaces without silently normalizing."""
import json,pathlib,duckdb
from audit_datasets import q,blank
OUT=pathlib.Path(os.environ.get('DEALPROOF_AUDIT_OUT', pathlib.Path(__file__).resolve().parents[1]/'data/processed/feasibility'))
c=duckdb.connect(str(OUT/'audit.duckdb'),read_only=True); c.execute("SET memory_limit='1GB'"); c.execute('SET threads=2'); result={}
for table in ['receipts','goods_receipts']:
 for col in ['Cantidad adjudicada','Cantidad planeada','Cantidad Recibida','Cantidad por Recibir']:
  raw=q(col); grouped=f"regexp_full_match({raw},'[+-]?[0-9]{{1,3}}(,[0-9]{{3}})+(\\.[0-9]+)?')"
  rows=c.execute(f'''SELECT count(*) FILTER(WHERE try_cast({raw} AS DOUBLE) IS NULL AND {grouped}), count(*) FILTER(WHERE try_cast({raw} AS DOUBLE) IS NULL AND NOT {grouped} AND NOT {blank(col)}) FROM {table}''').fetchone()
  result[table+'_'+col]={'comma_grouped_not_directly_parseable':rows[0],'other_unparseable':rows[1]}
 # Sensitivity check only: removing grouped commas is NOT an established adapter policy.
 def num(col):
  raw=q(col); return f"try_cast(replace({raw},',','') AS DOUBLE)"
 result[table+'_comma_removal_sensitivity']=dict(zip(['received_gt_awarded','received_plus_remaining_ne_awarded'],c.execute(f'''SELECT count(*) FILTER(WHERE {num('Cantidad Recibida')}>{num('Cantidad adjudicada')}),count(*) FILTER(WHERE abs({num('Cantidad Recibida')}+{num('Cantidad por Recibir')}-{num('Cantidad adjudicada')})>0.000001) FROM {table}''').fetchone()))
result['contract_purchase_process_namespace']=c.execute('''SELECT regexp_extract("Proceso de Compra",'^([A-Za-z0-9]+[.][A-Za-z]+)',1),count(*) FROM contracts GROUP BY 1''').fetchall()
result['receipt_item_ref_placeholder_counts']=c.execute('''SELECT count(*) FILTER(WHERE lower(trim("Referencia de articulos")) IN ('no definido','no especificado','n/a')),count(DISTINCT "Identificador del Contrato") FROM receipts WHERE "Descripción" IS NOT NULL''').fetchone()
result['goods_status_description_dates']=dict(zip(['confirmed_rows','confirmed_with_description','confirmed_with_description_and_both_dates','confirmed_agreements_with_description_and_both_dates'],c.execute('''SELECT count(*),count(*) FILTER(WHERE "Descripción" IS NOT NULL AND lower(trim("Descripción")) NOT IN ('no definido','no especificado','n/a')), count(*) FILTER(WHERE "Descripción" IS NOT NULL AND lower(trim("Descripción")) NOT IN ('no definido','no especificado','n/a') AND "Fecha de Entrega Esperada" IS NOT NULL AND "Fecha de Entrega Real" IS NOT NULL),count(DISTINCT "Identificador del Contrato") FILTER(WHERE "Descripción" IS NOT NULL AND lower(trim("Descripción")) NOT IN ('no definido','no especificado','n/a') AND "Fecha de Entrega Esperada" IS NOT NULL AND "Fecha de Entrega Real" IS NOT NULL) FROM goods_receipts WHERE "Estado del contrato"='Confirmado' ''').fetchone()))
(OUT/'format_analysis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)); print(json.dumps(result,ensure_ascii=False,indent=2)); c.close()
# Remove free-text purpose grouping from the distributable aggregate profile.
p=OUT/'profiles.json'; obj=json.loads(p.read_text()); obj['queries'].pop('modifications_Proposito modificacion_true',None); p.write_text(json.dumps(obj,ensure_ascii=False,indent=2))
p=OUT/'profile_run.log'; p.write_text('\n'.join(line for line in p.read_text().splitlines() if not line.startswith('modifications_Proposito modificacion_'))+'\n')
