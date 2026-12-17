import os
"""Read-only SECOP CSV audit. Outputs restricted/minimized data under data/processed.
No source rows or free text are printed. No training or annotation is performed.
"""
import argparse, csv, datetime as dt, hashlib, json, os, pathlib, shutil, time
import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATASETS = {
 'contracts': ('jbjy-vk9h', ['ID Contrato','Proceso de Compra','Tipo de Contrato','Estado Contrato','Fecha de Firma','Fecha de Inicio del Contrato','Fecha de Fin del Contrato','Condiciones de Entrega','Ultima Actualizacion','URLProceso','Objeto del Contrato','Descripcion del Proceso','Codigo Proveedor','Codigo Entidad']),
 'execution': ('mfmm-jqmq', None),
 'modifications': ('u8cx-r425', ['Identificador','ID Contrato','Identificador modificacion','Fecha de aprobacion','Fecha creacion','Fecha version','Fecha inicio contrato','Fecha fin contrato','Fecha inicio entrega','Fecha fin entrega','Descripcion','Proposito modificacion','Dias extendidos','Estado modificacion','Numero version','Sustituto version','Version anterior del contrato','Valor Modificacion','Fecha de carga','Marca de tiempo CDC']),
 'additions': ('cb9c-h8sn', None),
 'processes': ('p6dx-8zbt', ['ID del Proceso','ID del Portafolio','ID Contrato','Tipo de Contrato','Fecha Adjudicacion','Fecha de Publicacion del Proceso','Fecha de Ultima Publicación','URLProceso'])
}

def q(s): return '"'+s.replace('"','""')+'"'
def blank(s): return f"({q(s)} IS NULL OR trim({q(s)}) = '' OR lower(trim({q(s)})) IN ('no definido','no definido.','no especificado','n/a','null'))"
def main():
 p=argparse.ArgumentParser(); p.add_argument('--data-dir', default=os.environ.get('DEALPROOF_DATA_DIR')); a=p.parse_args()
 if not a.data_dir: p.error('--data-dir or DEALPROOF_DATA_DIR required')
 source=pathlib.Path(a.data_dir).resolve(); out=pathlib.Path(os.environ.get('DEALPROOF_AUDIT_OUT', ROOT/'data/processed/feasibility')); out.mkdir(parents=True,exist_ok=True)
 if shutil.disk_usage(out).free < 20*1024**3: raise RuntimeError('Need at least 20 GiB free for bounded audit')
 con=duckdb.connect(str(out/'audit.duckdb')); con.execute("SET memory_limit='1GB'"); con.execute('SET threads=2'); con.execute('SET preserve_insertion_order=false'); con.execute("SET max_temp_directory_size='16GB'"); con.execute('SET temp_directory = ?', [str(out/'tmp')])
 result={'started_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'duckdb':duckdb.__version__, 'memory_limit':'1GB','threads':2,'datasets':{}}
 def save(): (out/'audit_summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str))
 for name,(sid,keep) in DATASETS.items():
  path=source/(name+'.csv'); before=path.stat(); t=time.monotonic(); print('Scanning '+name,flush=True)
  with path.open(encoding='utf-8-sig',newline='') as f: headers=next(csv.reader(f))
  assert len(headers)==len(set(headers)), 'Repeated headers'
  keep=keep or headers
  if set(keep)-set(headers): raise RuntimeError('Required header mismatch: '+name)
  info={'dataset_id':sid,'file':path.name,'bytes':before.st_size,'mtime_utc':dt.datetime.fromtimestamp(before.st_mtime,dt.timezone.utc).isoformat(),'header_count':len(headers),'headers':headers,'selected_columns':keep}
  result['datasets'][name]=info; save()
  # Count every field, including excluded columns, without saving their contents.
  relation="read_csv(?, header=true, all_varchar=true, delim=',', quote='\"', escape='\"', strict_mode=true, ignore_errors=false, null_padding=false, parallel=false, max_line_size=16777216)"
  try:
   cols=', '.join(f'count({q(h)}) AS {q(h)}' for h in headers)
   counts=con.execute(f'SELECT count(*) AS n, {cols} FROM {relation}',[str(path)]).fetchone()
   info['rows']=counts[0]; info['null_counts']={h:counts[0]-counts[i+1] for i,h in enumerate(headers)}; info['strict_parse']='passed'
   select=', '.join(q(h) for h in keep)
   con.execute(f'CREATE OR REPLACE TABLE {name} AS SELECT row_number() over () AS source_record, {select} FROM {relation}',[str(path)])
  except duckdb.Error as e:
   info['strict_parse']='failed'; info['error_class']=type(e).__name__; save()
   # Explicit recovery: stream CSV, preserve original logical record locators,
   # record rejected widths/EOF errors, save only the approved projection.
   counts=[0]*len(headers); accepted=0; rejected=[]; n=0
   derived=out/(name+'_recovered_projection.csv')
   positions=[headers.index(h) for h in keep]
   with path.open(encoding='utf-8-sig',newline='') as f, derived.open('w',encoding='utf-8',newline='') as target:
    reader=csv.reader(f,strict=True); next(reader); writer=csv.writer(target); writer.writerow(['source_record']+keep)
    try:
     for n,row in enumerate(reader,1):
      if len(row)!=len(headers):
       rejected.append({'logical_record':n,'physical_end_line':reader.line_num,'fields':len(row)}); continue
      accepted+=1
      for i,value in enumerate(row): counts[i]+=bool(value)
      writer.writerow([n]+[row[i] for i in positions])
    except (csv.Error,UnicodeError) as err:
     rejected.append({'after_logical_record':n,'physical_end_line':reader.line_num,'error_class':type(err).__name__})
   info['rows']=accepted; info['recovery']='explicit Python csv strict reader; bad-width records excluded, incomplete terminal record not included'; info['rejected_records']=rejected
   info['null_counts']={h:accepted-counts[i] for i,h in enumerate(headers)}
   con.execute(f'CREATE OR REPLACE TABLE {name} AS SELECT * FROM read_csv(?,header=true,all_varchar=true,strict_mode=true,ignore_errors=false)',[str(derived)])
  key={'contracts':'ID Contrato','execution':'Identificador del Contrato','modifications':'ID Contrato','additions':'ID_Contrato','processes':'ID del Proceso'}[name]
  info['key']=key
  info['key_profile']=dict(zip(['missing','unique_nonempty','duplicate_key_excess'],con.execute(f'SELECT count(*) FILTER(WHERE {blank(key)}), count(DISTINCT {q(key)}) FILTER(WHERE NOT {blank(key)}), count(*) FILTER(WHERE NOT {blank(key)})-count(DISTINCT {q(key)}) FILTER(WHERE NOT {blank(key)}) FROM {name}').fetchone()))
  info['semantic_missing_counts']={h:con.execute(f'SELECT count(*) FILTER(WHERE {blank(h)}) FROM {name}').fetchone()[0] for h in keep}
  # Hash all original bytes. No raw fields leave the local process.
  digest=hashlib.sha256()
  with path.open('rb') as f:
   while block:=f.read(8*1024**2): digest.update(block)
  info['sha256']=digest.hexdigest(); after=path.stat(); info['size_mtime_unchanged']=before.st_size==after.st_size and before.st_mtime_ns==after.st_mtime_ns
  info['seconds']=round(time.monotonic()-t,2); save(); print(json.dumps({'dataset':name,'rows':info['rows'],'strict_parse':info['strict_parse'],'seconds':info['seconds']}),flush=True)
 result['completed_at_utc']=dt.datetime.now(dt.timezone.utc).isoformat(); save(); con.close()
if __name__=='__main__': main()
