import os
"""Fetch public dataset metadata and aggregate counts only; never upload local data."""
import concurrent.futures, datetime as dt, json, pathlib, urllib.request
OUT=pathlib.Path(os.environ.get('DEALPROOF_AUDIT_OUT', pathlib.Path(__file__).resolve().parents[1]/'data/processed/feasibility'))
SOURCES={'contracts':'jbjy-vk9h','execution':'mfmm-jqmq','modifications':'u8cx-r425','additions':'cb9c-h8sn','processes':'p6dx-8zbt'}
def check(name,id):
 result={'dataset_id':id,'checked_at':dt.datetime.now(dt.timezone.utc).isoformat()}
 for kind,url in [('metadata',f'https://www.datos.gov.co/api/views/{id}.json'),('count',f'https://www.datos.gov.co/resource/{id}.json?$select=count(*)')]:
  result[kind+'_url']=url
  try:
   with urllib.request.urlopen(url,timeout=45) as r: obj=json.load(r)
   (OUT/f'{name}_{kind}.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2))
   if kind=='count': result['rows']=int(obj[0]['count'])
   else:
    result.update({k:obj.get(k) for k in ['name','rowsUpdatedAt','viewLastModified','licenseId','publicationDate']})
  except Exception as e: result[kind+'_error']=type(e).__name__
 (OUT/f'{name}_source_check.json').write_text(json.dumps(result,indent=2)); print(json.dumps(result),flush=True)
if __name__=='__main__':
 OUT.mkdir(parents=True,exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool: list(pool.map(lambda x:check(*x),SOURCES.items()))
