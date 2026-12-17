"""Aggregate-only investigation of flattened OCDS hierarchy and full SECOP overlap."""
import datetime as dt,json,pathlib
import duckdb
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'data/processed/ocds_2022_feasibility'
def q(v):return '"'+v.replace('"','""')+'"'
c=duckdb.connect(str(OUT/'ocds.duckdb'));c.execute("SET memory_limit='1GB'");c.execute('SET threads=2');c.execute("SET max_temp_directory_size='8GB'");c.execute('SET temp_directory=?',[str(OUT/'tmp')])
c.execute('ATTACH ? AS secop (READ_ONLY)',[str(ROOT/'data/processed/feasibility_current/audit.duckdb')])
R={'queried_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'queries':{}}
def run(label,sql):
 cur=c.execute(sql);cols=[d[0] for d in cur.description];R['queries'][label]={'sql':sql,'results':[dict(zip(cols,r)) for r in cur.fetchall()]};(OUT/'profiles.json').write_text(json.dumps(R,ensure_ascii=False,indent=2,default=str));print('Completed '+label,flush=True)
def ids(table,col):
 run('namespace_'+table+'_'+col,f'''SELECT CASE WHEN {q(col)} IS NULL OR trim({q(col)})='' THEN 'missing' WHEN regexp_matches({q(col)},'^CO1[.]PCCNTR[.]') THEN 'CO1.PCCNTR' WHEN regexp_matches({q(col)},'^CO1[.]') THEN regexp_extract({q(col)},'^(CO1[.][A-Za-z]+)',1) WHEN regexp_full_match({q(col)},'[0-9]+') THEN 'digits only' WHEN regexp_matches({q(col)},'^ocds-') THEN 'ocds identifier' ELSE 'other (not exposed)' END AS namespace,count(*) AS rows,count(DISTINCT {q(col)}) AS distinct_values FROM {q(table)} GROUP BY 1 ORDER BY 2 DESC''')
for col in ['plataforma','tag','anio','mes','correcto','language','tender_procurementMethod']:
 run('main_'+col,'SELECT '+q(col)+',count(*) AS rows FROM main GROUP BY 1 ORDER BY 2 DESC LIMIT 50')
for table,col in [('main','ocid'),('main','id'),('main','tender_id'),('contracts','id'),('contracts','awardID'),('contracts_items','id'),('contracts_items','classification_id')]:ids(table,col)
for name in ['main','contracts','awards','contracts_items','awards_items','tender_items']:
 run('keys_'+name,f'SELECT count(*) AS rows,count(DISTINCT "_link") AS distinct_links,count(*) FILTER(WHERE "_link" IS NULL) AS missing_links,count(DISTINCT id) AS distinct_ids FROM {q(name)}')
 cols=[x[0] for x in c.execute('DESCRIBE '+q(name)).fetchall() if x[0]!='source_record']
 run('duplicates_'+name,'SELECT sum(n-1) AS excess_exact_rows FROM (SELECT count(*) n FROM '+q(name)+' GROUP BY '+','.join(map(q,cols))+')')
for child,parent,fk in [('contracts','main','_link_main'),('awards','main','_link_main'),('contracts_items','contracts','_link_contracts'),('awards_items','awards','_link_awards'),('tender_items','main','_link_main'),('contracts_items_additionalClassifications','contracts_items','_link_contracts_items')]:
 run('foreign_key_'+child,f'SELECT count(*) AS rows,count(*) FILTER(WHERE EXISTS(SELECT 1 FROM {q(parent)} p WHERE p."_link"=t.{q(fk)})) AS matched_parent_rows FROM {q(child)} t')
for name in ['contracts_items','awards_items','tender_items']:
 run('item_profile_'+name,f'''SELECT count(*) AS rows,count(*) FILTER(WHERE description IS NOT NULL AND trim(description)<>'') AS descriptions_present,count(*) FILTER(WHERE description=classification_description) AS description_equals_classification,count(*) FILTER(WHERE id=classification_id) AS id_equals_classification,count(*) FILTER(WHERE regexp_full_match(classification_id,'[0-9]{{8}}')) AS eight_digit_classification,count(DISTINCT classification_id) AS distinct_classification_codes FROM {q(name)}''')
for name,parent in [('contracts_items','_link_contracts'),('awards_items','_link_awards'),('tender_items','_link_main')]:
 run('items_per_parent_'+name,f'SELECT count(*) AS parents,min(n) AS minimum,max(n) AS maximum,sum(n) AS rows,count(*) FILTER(WHERE n=1) AS single_item_parents FROM (SELECT {q(parent)},count(*) n FROM {q(name)} GROUP BY 1)')
run('contract_item_main_consistency','''SELECT count(*) AS linked_rows,count(*) FILTER(WHERE i."_link_main"<>a."_link_main") AS different_main_link FROM contracts_items i JOIN contracts a ON a."_link"=i."_link_contracts"''')
run('stage_identity','''SELECT count(*) AS contract_item_rows,count(*) FILTER(WHERE EXISTS(SELECT 1 FROM tender_items t WHERE t."_link_main"=i."_link_main" AND t.id=i.id AND t.description IS NOT DISTINCT FROM i.description AND t.classification_id IS NOT DISTINCT FROM i.classification_id)) AS same_tender_item_content,count(*) FILTER(WHERE EXISTS(SELECT 1 FROM awards_items t WHERE t."_link_main"=i."_link_main" AND t.id=i.id AND t.description IS NOT DISTINCT FROM i.description AND t.classification_id IS NOT DISTINCT FROM i.classification_id)) AS same_award_item_content FROM contracts_items i''')
run('contract_award_key','''SELECT count(*) AS contracts,count(*) FILTER(WHERE EXISTS(SELECT 1 FROM awards a WHERE a."_link_main"=t."_link_main" AND a.id=t.awardID)) AS matched_award_parent FROM contracts t''')
for col in ['date','fecha_$date','fechaActualizacion_$date']:
 run('date_'+col,'SELECT count(*) AS rows,count(*) FILTER(WHERE '+q(col)+' IS NULL) AS missing,min(try_cast('+q(col)+' AS TIMESTAMP)) AS earliest,max(try_cast('+q(col)+' AS TIMESTAMP)) AS latest,count(*) FILTER(WHERE '+q(col)+' IS NOT NULL AND try_cast('+q(col)+' AS TIMESTAMP) IS NULL) AS not_iso_timestamp FROM main')
for col in ['dateSigned','period_startDate','period_endDate','period_durationInDays']:
 run('contract_'+col,'SELECT count(*) AS rows,count(*) FILTER(WHERE '+q(col)+' IS NULL OR trim('+q(col)+")='') AS missing FROM contracts")
for name in ['planning_milestones','tender_milestones']:
 run('milestone_types_'+name,'SELECT type,status,count(*) AS rows,count(*) FILTER(WHERE dueDate IS NULL) AS missing_dueDate FROM '+name+' GROUP BY 1,2 ORDER BY 3 DESC')
run('full_execution_scope','''SELECT count(*) AS execution_rows,count(DISTINCT "Identificador del Contrato") AS agreement_ids,count(*) FILTER(WHERE "Tipo de Ejecucion"='Recepción de artículos') AS receipt_rows,count(DISTINCT "Identificador del Contrato") FILTER(WHERE "Tipo de Ejecucion"='Recepción de artículos') AS receipt_agreements FROM secop.execution''')
for col in ['id','awardID']:
 run('execution_contract_'+col,f'''SELECT count(*) AS ocds_rows,count(DISTINCT {q(col)}) AS distinct_ocds_ids,count(*) FILTER(WHERE EXISTS(SELECT 1 FROM secop.execution e WHERE e."Identificador del Contrato"=a.{q(col)})) AS matched_ocds_rows,count(DISTINCT {q(col)}) FILTER(WHERE EXISTS(SELECT 1 FROM secop.execution e WHERE e."Identificador del Contrato"=a.{q(col)})) AS matched_agreement_ids FROM contracts a''')
run('receipt_direct_contracts','''SELECT count(*) AS receipt_rows,count(DISTINCT e."Identificador del Contrato") AS agreements FROM secop.execution e WHERE e."Tipo de Ejecucion"='Recepción de artículos' AND EXISTS(SELECT 1 FROM contracts a WHERE a.id=e."Identificador del Contrato")''')
run('secop_contract_overlap','''SELECT count(*) AS ocds_contract_rows,count(DISTINCT a.id) AS ocds_ids,count(*) FILTER(WHERE EXISTS(SELECT 1 FROM secop.contracts s WHERE s."ID Contrato"=a.id)) AS matched_ocds_rows FROM contracts a''')
run('secop_item_direct_agreement_id','''SELECT count(*) AS item_rows,count(*) FILTER(WHERE EXISTS(SELECT 1 FROM secop.execution e WHERE e."Identificador del Contrato"=a.id)) AS items_with_execution_agreement_match FROM contracts_items i JOIN contracts a ON a."_link"=i."_link_contracts"''')
run('uri_hosts','''SELECT regexp_extract(uri,'^https?://([^/]+)',1) AS host,count(*) AS rows FROM main GROUP BY 1''')
c.close()
