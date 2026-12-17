"""Export ten explicitly unmatched diagnostic records, never gold/matched cases."""
import datetime as dt,json,pathlib,re
import duckdb
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'data/processed/ocds_2022_feasibility'
c=duckdb.connect(str(OUT/'ocds.duckdb'),read_only=True);c.execute("SET memory_limit='1GB'");c.execute('SET threads=2')
cur=c.execute('''SELECT c.source_record AS contract_source_record,i.source_record AS item_source_record,m.source_record AS main_source_record,m.ocid,c.id AS contract_id,i.id AS item_id,i.classification_id AS classification_code,sha256(i.description) AS description_sha256,c.dateSigned,c.period_startDate,c.period_endDate,m.date AS compiled_date,m.uri AS source_uri FROM contracts c JOIN contracts_items i ON i."_link_contracts"=c."_link" JOIN main m ON m."_link"=c."_link_main" ORDER BY c.source_record,i.source_record LIMIT 10''')
cases=[dict(zip([d[0] for d in cur.description],row)) for row in cur.fetchall()]
for case in cases:
 assert re.fullmatch('[0-9]+',case['contract_id'])
 assert re.fullmatch('ocds-[A-Za-z0-9_-]+',case['ocid'])
 case.update({'diagnostic_only':True,'matched_receipt_records':0,'required_quantity':None,'unit':None,'item_delivery_deadline':None,'original_requirement_verified':False,'relation_label':None,'obligation_status':'not assessable','reason':'SECOP I identifiers do not map to the SECOP II execution source; structured quantity, unit and item deadline absent'})
(OUT/'unmatched_diagnostics.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2))
# Timing flags use an explicit audit date, not a moving current-date query.
queries={
 'main_update_sensitivity':'''SELECT count(*) AS rows,count(*) FILTER(WHERE epoch_ms(try_cast("fechaActualizacion_$date" AS BIGINT))>try_cast(date AS TIMESTAMP)) AS update_after_compiled_date,count(*) FILTER(WHERE epoch_ms(try_cast("fechaActualizacion_$date" AS BIGINT))<try_cast(date AS TIMESTAMP)) AS update_before_compiled_date FROM main''',
 'signed_date_review_flags':'''SELECT count(*) FILTER(WHERE try_cast(c.dateSigned AS TIMESTAMP)>TIMESTAMP '2026-12-17 23:59:59') AS after_audit_day,count(*) FILTER(WHERE try_cast(c.dateSigned AS TIMESTAMP)>try_cast(m.date AS TIMESTAMP)) AS after_compiled_date FROM contracts c JOIN main m ON c."_link_main"=m."_link"'''
}
r={}
for key,sql in queries.items():
 cur=c.execute(sql);r[key]={'sql':sql,'results':[dict(zip([d[0] for d in cur.description],cur.fetchone()))]}
(OUT/'temporal_flags.json').write_text(json.dumps(r,indent=2))
print('Saved 10 unmatched diagnostic records. Matched obligation-to-receipt cases: 0; no labels assigned.');c.close()
