"""Inspect a receipt before fetching a supplier contract. Uses the targeted URL cache."""
import argparse
import fcntl
import hashlib
import json
import re
import subprocess
import time
from urllib.parse import urljoin, urlsplit

from dncp_targeted import BASE, OUT, Fetcher, follow, listed, norm, plain
from dncp_targeted_lines import extract_pages

DEST = OUT/'reverse'
DEST.mkdir(exist_ok=True)
STATE = DEST/'manifest.json'


def store(rows):
    tmp = STATE.with_suffix('.tmp')
    tmp.write_text(json.dumps(rows, ensure_ascii=False, indent=2))
    tmp.replace(STATE)


def document(fetch, url):
    path = fetch.fetch(url,'document')
    if path.suffix != '.pdf':
        raise ValueError('attachment_not_pdf')
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    lines = DEST/(digest+'.json')
    if not lines.exists():
        native = DEST/(digest+'.txt')
        subprocess.run(['pdftotext','-layout','-l','5',str(path),str(native)],check=True,timeout=30)
        pages = extract_pages(path,native,OUT.parent/'paraguay_dncp_round2/tools/runtime_env.json')
        lines.write_text(json.dumps(pages,ensure_ascii=False))
    return dict(url=url,sha256=digest,path=str(path.relative_to(OUT)),pages=str(lines.relative_to(OUT)))


def run(fetch,row):
    page,_ = fetch.html(row['indicator'])
    candidates = list(dict.fromkeys(listed(page,r'recep|conformidad')))
    row['receipt_links'] = candidates
    if not candidates:
        return 'no_receipt_attachment_on_page'
    contract = row['indicator'].split('/entregables.html')[0]+'.html'
    main,path = fetch.html(contract)
    heading = re.search(r'<h1[^>]*>(.*?)</h1>',path.read_text(errors='replace'),re.S)
    title = plain(heading[1]) if heading else ''
    ident = re.search(r'\b\d{6}\b',title)
    if not ident:
        return 'id_unresolved'
    row.update(id=ident[0],title=title,contract=contract,order_query=urlsplit(row['indicator']).query)
    if re.search(r'construccion de|empedrado|reparacion de caminos|pavimentacion|consultoria',norm(title)):
        return 'works_or_services'
    row['receipt'] = document(fetch,candidates[0])
    docs = follow(main,'/documentos.html')
    if not docs:
        return 'contract_inventory_missing'
    inventory,_ = fetch.html(docs)
    row['original_links'] = list(listed(inventory,r'^(orden de compra o contrato|contrato)\b'))
    row['amendment_or_warning_links'] = list(listed(inventory,r'adenda|convenio modificatorio|aviso de atraso|intimacion'))
    if row['original_links']:
        row['original'] = document(fetch,row['original_links'][0])
    return 'content_review_required'


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('urls',nargs='+')
    args=ap.parse_args()
    if len(args.urls)>5:
        ap.error('Maximum five indicator pages per batch')
    with (OUT/'.collection.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        rows=json.loads(STATE.read_text()) if STATE.exists() else {}
        fetch=Fetcher()
        for url in args.urls:
            if not re.fullmatch(re.escape(BASE)+r'/licitaciones/adjudicacion/contrato/[\w-]+/entregables\.html(?:\?ordenId=[\w%+-]+)?',url):
                ap.error('Expected an official supplier-contract indicator URL')
            if url not in rows and len(rows)>=30:
                ap.error('Thirty candidate URL limit reached')
            row=rows.setdefault(url,dict(indicator=url))
            if row.get('status') not in (None,'retry'):
                continue
            start=time.monotonic()
            try:
                row['status']=run(fetch,row)
            except (RuntimeError,ValueError,OSError,subprocess.SubprocessError) as exc:
                row.update(status='retry',error=type(exc).__name__)
            row['machine_seconds']=round(time.monotonic()-start,1)
            store(rows)
            print(row.get('id'),row['status'],flush=True)


if __name__=='__main__':
    main()
