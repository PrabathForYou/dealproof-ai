"""Additional no-PII checks: timing, missing fields, duplication and namespace limits."""
import datetime as dt,json,pathlib
import duckdb
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'data/processed/ocds_2022_feasibility'
c=duckdb.connect(str(OUT/'ocds.duckdb'),read_only=True);c.execute("SET memory_limit='1GB'");c.execute('SET threads=2')
R={'queried_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'queries':{}}
def q(s):return '"'+s.replace('"','""')+'"'
def run(name,sql):
 cur=c.execute(sql);R['queries'][name]={'sql':sql,'results':[dict(zip([d[0] for d in cur.description],r)) for r in cur.fetchall()]};(OUT/'extended_profiles.json').write_text(json.dumps(R,ensure_ascii=False,indent=2,default=str))
for col in ['fecha_$date','fechaActualizacion_$date']:
 run('format_'+col,'SELECT length('+q(col)+') AS length,regexp_full_match('+q(col)+",'[0-9]+') AS digit_only,count(*) AS rows FROM main GROUP BY 1,2 ORDER BY 3 DESC")
 run('milliseconds_sensitivity_'+col,'SELECT min(epoch_ms(try_cast('+q(col)+' AS BIGINT))) AS earliest,max(epoch_ms(try_cast('+q(col)+' AS BIGINT))) AS latest,count(*) FILTER(WHERE cast(epoch_ms(try_cast('+q(col)+' AS BIGINT)) AS DATE)=cast(try_cast(date AS TIMESTAMP) AS DATE)) AS same_day_as_release_date FROM main')
for col in ['dateSigned','period_startDate','period_endDate']:
 run('parse_contract_'+col,'SELECT count(*) FILTER(WHERE '+q(col)+' IS NOT NULL AND try_cast('+q(col)+' AS TIMESTAMP) IS NULL) AS unparseable,min(try_cast('+q(col)+' AS TIMESTAMP)) AS earliest,max(try_cast('+q(col)+' AS TIMESTAMP)) AS latest FROM contracts')
run('contract_period_quality', '''SELECT count(*) FILTER(WHERE try_cast(period_durationInDays AS DOUBLE) IS NULL AND period_durationInDays IS NOT NULL) AS invalid_duration,count(*) FILTER(WHERE try_cast(period_durationInDays AS DOUBLE)<0) AS negative_duration,count(*) FILTER(WHERE try_cast(period_endDate AS TIMESTAMP)<try_cast(period_startDate AS TIMESTAMP)) AS end_before_start FROM contracts''')
for name in ['contracts_items','awards_items','tender_items']:
 run('classification_length_'+name,'SELECT length(classification_id) AS length,classification_scheme,count(*) AS rows FROM '+name+' GROUP BY 1,2 ORDER BY 3 DESC')
run('main_uniqueness','''SELECT count(*) AS rows,count(DISTINCT ocid) AS unique_ocids,count(DISTINCT tender_id) AS unique_tender_ids,count(DISTINCT uri) AS distinct_source_uris,count(*) FILTER(WHERE regexp_matches(uri,'/consultas/detalleProceso[.]do')) AS secop_i_detail_uris,count(*) FILTER(WHERE regexp_matches(id,'CO1[.]') OR regexp_matches(ocid,'CO1[.]') OR regexp_matches(tender_id,'CO1[.]')) AS embedded_co1_identifiers FROM main''')
run('contract_id_relationships','''SELECT count(*) AS rows,count(*) FILTER(WHERE c.id=c.awardID) AS contract_id_equals_award_id,count(*) FILTER(WHERE c.id=m.id) AS contract_id_equals_release_id,count(*) FILTER(WHERE c.id=m.tender_id) AS contract_id_equals_tender_id FROM contracts c JOIN main m ON c."_link_main"=m."_link"''')
run('contract_text_quality', '''SELECT count(*) AS contracts,count(*) FILTER(WHERE description IS NULL OR trim(description)='') AS missing_description,count(*) FILTER(WHERE title IS NULL OR trim(title)='') AS missing_title,count(*) FILTER(WHERE description=title) AS same_description_title,count(*) FILTER(WHERE regexp_matches(lower(coalesce(description,'')||' '||coalesce(title,'')),'[0-9]+[ ]+(unidades|kilogramos|kilos|litros|toneladas|cajas|metros)')) AS numeric_unit_keyword_candidates,count(*) FILTER(WHERE regexp_matches(lower(coalesce(description,'')||' '||coalesce(title,'')),'(entregar|entrega|suministr|compraventa|adquisici)')) AS purchase_delivery_keyword_candidates FROM contracts''')
run('extra_classification_identity','''SELECT count(*) AS rows,count(*) FILTER(WHERE a.id=i.id) AS same_id_as_contract_item,count(*) FILTER(WHERE a.description=i.description) AS same_description_as_contract_item FROM contracts_items_additionalClassifications a JOIN contracts_items i ON i."_link"=a."_link_contracts_items"''')
for name in ['planning_milestones','tender_milestones']:
 run('milestone_title_code_'+name, "SELECT count(*) AS rows,count(*) FILTER(WHERE title IN ('Fecha de Cargue en el SECOP','Fecha de Cargue en SECOP','Fecha de Publicación','Fecha de Publicacion')) AS upload_publication_named,count(*) FILTER(WHERE regexp_matches(lower(coalesce(title,'')),'entrega|recepci|delivery')) AS delivery_keyword_titles FROM "+name)
# No free-text values or stage-specific dates are repurposed as delivery deadlines.
inv=json.loads((OUT/'inventory.json').read_text())
required={'contract_item_quantity':('contracts_items','quantity'),'contract_item_unit':('contracts_items','unit_name'),'contract_item_delivery_deadline':('contracts_items','deliveryDate'),'contract_item_document':('contracts_items','documents'),'contract_amendments':('contracts','amendments')}
R['absent_fields']={k:{'table':t,'field':f,'header_present':f in inv['files'][t]['columns']} for k,(t,f) in required.items()}
R['document_or_amendment_header_candidates']={n:[h for h in d['columns'] if any(w in h.lower() for w in ['document','amend','quantity','unidad','unit_','delivery'])] for n,d in inv['files'].items()}
(OUT/'extended_profiles.json').write_text(json.dumps(R,ensure_ascii=False,indent=2,default=str));c.close();print('Saved additional aggregate timing, classification, free-text-screen and field-absence checks.')
