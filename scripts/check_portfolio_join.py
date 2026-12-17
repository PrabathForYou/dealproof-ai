import os
"""Validate the discovered CO1.BDOS portfolio join, using a semi-join only."""
import os,json,pathlib,duckdb
OUT=pathlib.Path(os.environ.get('DEALPROOF_AUDIT_OUT', pathlib.Path(__file__).resolve().parents[1]/'data/processed/feasibility'))
c=duckdb.connect(str(OUT/'audit.duckdb')); c.execute("SET memory_limit='1GB'"); c.execute('SET threads=2'); c.execute("SET preserve_insertion_order=false")
if 'ID del Portafolio' in [r[0] for r in c.execute('DESCRIBE processes').fetchall()]:
 source='processes'; params=[]
else:
 source="read_csv(?,header=true,all_varchar=true,strict_mode=true,ignore_errors=false,parallel=false,delim=',',quote='\"',escape='\"',null_padding=false,max_line_size=16777216)"; params=[str(pathlib.Path(os.environ['DEALPROOF_DATA_DIR'])/'processes.csv')]
sql=f'''CREATE OR REPLACE TABLE process_portfolio_matches AS SELECT p."ID del Proceso",p."ID del Portafolio",p."ID Contrato" FROM {source} p SEMI JOIN contracts a ON p."ID del Portafolio"=a."Proceso de Compra"'''
try: c.execute(sql,params)
except duckdb.Error as e: raise RuntimeError('Portfolio check failed: '+type(e).__name__+'; parser content suppressed') from None
result={'sql':sql,'source':'local processes.csv or retained table','results':{}}
for label,query in {
 'portfolio_overlap':'''SELECT count(*) AS process_rows,count(DISTINCT "ID del Proceso") AS distinct_processes,count(DISTINCT "ID del Portafolio") AS distinct_portfolios FROM process_portfolio_matches''',
 'contracts_covered':'''SELECT count(*) AS contract_rows,count(*) FILTER(WHERE "ID Contrato" IN (SELECT "ID Contrato" FROM goods)) AS goods_contract_rows FROM contracts a WHERE EXISTS(SELECT 1 FROM process_portfolio_matches p WHERE p."ID del Portafolio"=a."Proceso de Compra")''',
 'contract_key_comparison':'''SELECT count(*) AS portfolio_contract_pairs,count(*) FILTER(WHERE p."ID Contrato"=a."ID Contrato") AS same_contract_id,count(*) FILTER(WHERE p."ID Contrato" IS NULL OR p."ID Contrato" IN ('No Adjudicado','No definido','No Definido')) AS unavailable_process_contract_id FROM process_portfolio_matches p JOIN contracts a ON p."ID del Portafolio"=a."Proceso de Compra"'''
}.items():
 cur=c.execute(query); keys=[d[0] for d in cur.description]; result['results'][label]=[dict(zip(keys,r)) for r in cur.fetchall()]
(OUT/'portfolio_join.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)); print(json.dumps(result,ensure_ascii=False),flush=True); c.close()
