"""Small, resumable DNCP inventory and evidence review batches (local files only)."""
import argparse
import fcntl
import hashlib
import html
import json
import os
import re
import subprocess
import time
import unicodedata
from pathlib import Path
from urllib.parse import urlencode, urljoin

os.environ['DNCP_OUTPUT'] = 'data/processed/paraguay_dncp_targeted'
os.environ['DNCP_CURL'] = '1'
from dncp_pilot_fetch import Fetcher as CachedFetcher, Parser, OUT

BASE = 'https://www.contrataciones.gov.py'
MANIFEST = OUT / 'eligibility.json'


class Fetcher(CachedFetcher):
    """Limit network attempts per invocation, including failed downloads."""
    max_cached_urls = None

    def __init__(self):
        super().__init__()
        self.attempts = 0

    def fetch(self,url,kind='html',limit=None):
        absolute = urljoin(BASE,url)
        key = hashlib.sha256(absolute.encode()).hexdigest()
        old = self.records.get(key,{})
        cached = OUT/old.get('path','')
        if not cached.is_file() or cached.stat().st_size!=old.get('bytes'):
            if self.attempts>=60:
                raise RuntimeError('Batch request limit reached')
            self.attempts+=1
        return super().fetch(absolute,kind,limit or (2*1024**2 if kind=='html' else 8*1024**2))


def norm(value):
    return ''.join(c for c in unicodedata.normalize('NFD', value.lower())
                   if not unicodedata.combining(c))


def plain(value):
    return ' '.join(html.unescape(re.sub('<[^>]*>', ' ', value)).split())


def save(rows):
    tmp = MANIFEST.with_suffix('.tmp')
    tmp.write_text(json.dumps(rows, ensure_ascii=False, indent=2))
    tmp.replace(MANIFEST)


def listed(page, pattern):
    for row in page.rows:
        label = ' '.join(c['text'] for c in row[:3])
        if re.search(pattern, norm(label)):
            for cell in row:
                for link in cell['links']:
                    if 'download' in link['href']:
                        yield urljoin(BASE, link['href'])


def follow(page, ending):
    return next((a['href'] for a in page.links if ending in a['href']), None)


def discover(fetch, rows, term, page):
    url = BASE + '/buscador/contratos.html?' + urlencode(dict(
        nro_nombre_licitacion=term, estado_contrato='ADJ', page=page))
    source = fetch.fetch(url).read_text(errors='replace')
    for card in re.split(r'<h3\b', source)[1:]:
        link = re.search(r'href="(/licitaciones/adjudicacion/contrato/[^"]+\.html)"[^>]*>(.*?)</a>', card, re.S)
        ident = re.search(r'ID de Licitaci[oó]n\s+(\d{6})', plain(card))
        if not link or not ident:
            continue
        title = plain(link[2])
        if (norm(term) not in norm(title) and term != ident[1]) or re.search(r'servicio|alquiler|arrendamiento', norm(title)):
            continue
        url_contract = urljoin(BASE, link[1])
        rows.setdefault(url_contract, dict(id=ident[1], title=title, discovery=url,
                        category_query=term, status='queued'))
    save(rows)


def inspect(fetch, row, url):
    main, _ = fetch.html(url)
    def tab(label, substring):
        path = follow(main, substring)
        if not path:
            return Parser()
        row.setdefault('inventories', {})[label] = urljoin(BASE, path)
        return fetch.html(path)[0]
    docs = tab('documents', '/documentos.html')
    items = tab('award_items', '/items-adjudicados.html')
    orders = tab('orders', '/ordenes-compra.html')
    detail_pages = list(dict.fromkeys(a['href'] for a in orders.links if '/entregables.html' in a['href']))
    inventory = [url[:-5]+'/entregables.html'] + detail_pages[:1] + detail_pages[-1:]
    if '/entregables.html' in row['discovery']:
        inventory.insert(0,row['discovery'])
    receipt_links = []
    row['indicator_pages'] = []
    for page in dict.fromkeys(urljoin(BASE,p) for p in inventory):
        indicators, _ = fetch.html(page)
        row['indicator_pages'].append(page)
        receipt_links.extend(listed(indicators, r'recepc|conformidad'))
    sources = dict(contract=list(listed(docs, r'^(?:orden de compra o contrato|contrato)\b')),
                   receipt=list(dict.fromkeys(receipt_links)),
                   amendment=list(listed(docs, r'adenda|convenio modificatorio')),
                   warning=list(listed(docs, r'intimacion|aviso de atraso|notificacion de demora')))
    row.update(candidates=sources, award_item_rows=max(0,len(items.rows)-1),
               order_pages_seen=len({a['href'] for a in orders.links if '/entregables.html' in a['href']}))
    reasons = [f'no_{role}_link_in_screen' for role in ('contract','receipt') if not sources[role]]
    if not items.rows and not list(listed(docs,r'anexo|planilla|detalle de bienes')):
        row['schedule_review'] = 'inspect signed contract for embedded schedule'
    if reasons:
        row.update(status='screened_incomplete', reasons=reasons)
        return
    current = main
    for part in ('resumen-adjudicacion.html','/convocatoria/','/pliego.html','suministros-requeridos'):
        path = follow(current, part)
        if not path:
            row.update(status='review_needed', reasons=['delivery_plan_link_unresolved'])
            return
        current, cached = fetch.html(path)
    row['plan_url'] = urljoin(BASE,path)
    rules = []
    order_rules = []
    for r in current.rows:
        if not r:
            continue
        cell = norm(r[-1]['text'])
        if re.search(r'dias?.{0,100}(firma|suscripcion) del contrato',cell):
            rules.append(cell)
        elif re.search(r'\b\d{1,2}[/.-]\d{1,2}[/.-]20\d\d\b',cell) and (
                len(r)>=4 or 'entrega' in cell):
            rules.append(cell)
        elif 'orden' in cell and 'dias' in cell:
            order_rules.append(cell)
    row['deadline_candidates'] = list(dict.fromkeys(rules))[:4]
    if not rules:
        row.update(status='review_needed', reasons=['order_trigger_requires_original_evidence' if order_rules else 'no_fixed_or_signing_rule_in_table'])
        row['order_rules'] = list(dict.fromkeys(order_rules))[:4]
        return
    from dncp_targeted_lines import extract_pages, match_lines
    modifications = tab('modifications','modificaciones-contrato')
    verifications = tab('verifications','/verificaciones.html')
    row['modification_details'] = list(dict.fromkeys(urljoin(BASE,a['href']) for a in modifications.links
                                          if '/contrato/modificacion/' in a['href']))[:4]
    sources['warning'].extend(listed(verifications,r'intimacion|aviso de atraso|notificacion de demora'))
    for detail in row['modification_details'][:1]:
        amendment_page,_ = fetch.html(detail)
        amendment_docs = follow(amendment_page,'/documentos.html')
        if amendment_docs:
            inventory,_ = fetch.html(amendment_docs)
            sources['amendment'].extend(listed(inventory,r'adenda|convenio|modificatorio'))
    row['files'] = []
    seen = {}
    for role, links in sources.items():
        for link in list(dict.fromkeys(links))[:2]:
            pdf = fetch.fetch(link, 'document', limit=8*1024**2)
            digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
            entry = dict(role=role, url=link, sha256=digest, path=str(pdf.relative_to(OUT)))
            row['files'].append(entry)
            if digest in seen:
                entry['same_bytes_as'] = seen[digest]
            seen[digest] = link
            if pdf.suffix != '.pdf':
                continue
            output = OUT/'text'/f'{digest}.txt'
            if not output.exists():
                run = subprocess.run(['pdftotext','-layout','-l','12',str(pdf),'-'],capture_output=True,timeout=30)
                if run.returncode == 0:
                    output.write_bytes(run.stdout)
            if output.exists():
                lines = OUT/'text'/f'{digest}_lines.json'
                if not lines.exists():
                    runtime = OUT.parent/'paraguay_dncp_round2/tools/runtime_env.json'
                    lines.write_text(json.dumps(extract_pages(pdf,output,runtime),ensure_ascii=False))
                entry['lines'] = str(lines.relative_to(OUT))
                entry['candidate_pages'] = [i for i,p in enumerate(output.read_text(errors='replace').split('\f'),1)
                    if re.search(r'cantidad|unidad|recepcion|entrega|modific|atraso',norm(p))]
    row['candidate_pairs'] = match_lines(row['files'],OUT)
    row.update(status='review_needed', reasons=['verify_item_lines_event_identity_completion_and_versions'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--term')
    group.add_argument('--plan',help='Official goods plan with a numeric procurement slug for deadline-first discovery')
    group.add_argument('--indicator',help='Official indexed DNCP entregables URL for receipt-first screening')
    parser.add_argument('--rescreen',action='store_true',help='Repeat incomplete screens from the local cache')
    parser.add_argument('--page', type=int, default=1)
    parser.add_argument('--limit',type=int,choices=range(1,6),default=3)
    args = parser.parse_args()
    lock = (OUT/'.collection.lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX)
    rows = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    fetch = Fetcher()
    if args.plan:
        plan = re.fullmatch(r'https://www\.contrataciones\.gov\.py/licitaciones/convocatoria/(\d{6})-[^/]+/pliego/\d+/seccion/suministros-requeridos-[^/]+\.html',args.plan)
        if not plan:
            parser.error('Expected an official numeric procurement delivery-plan URL')
        args.term = plan[1]
        content,_ = fetch.html(args.plan)
        if not any(re.search(r'dias?.{0,100}(firma|suscripcion) del contrato|\b\d{1,2}[/.-]\d{1,2}[/.-]20\d\d\b',norm(r[-1]['text'])) for r in content.rows if r):
            print('Plan has no supported fixed or signature rule')
            return
        discover(fetch,rows,args.term,args.page)
        for row in rows.values():
            if row['id']==args.term:
                row['discovery_plan_url']=args.plan
        save(rows)
    elif args.indicator:
        match = re.fullmatch(r'(https://www\.contrataciones\.gov\.py/licitaciones/adjudicacion/contrato/[^/?#]+)/entregables\.html(?:\?ordenId=\d+)?',args.indicator)
        if not match:
            parser.error('Expected an official contract indicator URL')
        contract = match[1]+'.html'
        source = fetch.fetch(contract).read_text(errors='replace')
        heading = re.search(r'<h1[^>]*>(.*?)</h1>',source,re.S)
        title = plain(heading[1]) if heading else ''
        ident = re.search(r'\b(\d{6})\b',title)
        if not ident:
            parser.error('Procurement ID unresolved')
        args.term = args.indicator
        goods = re.search(r'adquisicion|provision|suministro|compra',norm(title)) and not re.search(r'servicio|obra civil|alquiler',norm(title))
        rows.setdefault(contract,dict(id=ident[1],title=title,discovery=args.indicator,category_query=args.term,
                        status='queued' if goods else 'review_needed',reasons=[] if goods else ['goods_scope_unresolved']))
        save(rows)
    else:
        discover(fetch,rows,args.term,args.page)
    batch = [(u,r) for u,r in rows.items() if r['category_query']==args.term and (r['status'] in ('queued','retrieval_incomplete') or args.rescreen and r['status']=='screened_incomplete')]
    batch.sort(key=lambda pair: {'queued':0,'retrieval_incomplete':1}.get(pair[1]['status'],2))
    for url,row in batch[:args.limit]:
        start = time.monotonic()
        try:
            inspect(fetch,row,url)
        except (RuntimeError,OSError,subprocess.TimeoutExpired) as exc:
            row.update(status='retrieval_incomplete',reasons=[type(exc).__name__])
        row['machine_seconds'] = round(time.monotonic()-start,1)
        save(rows)
    print({state:sum(r['status']==state for r in rows.values()) for state in sorted({r['status'] for r in rows.values()})})


if __name__ == '__main__':
    main()
