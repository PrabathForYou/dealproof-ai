"""Verify the bounded DNCP acquisition and append a privacy-minimal source index.

No extraction here constitutes a gold label. Source files are only read; derived
audit output is written under the ignored pilot directory. No network requests.
"""
import collections
import hashlib
import json
import pathlib
import subprocess
from dncp_pilot_fetch import OUT, ROOT

pilot = json.loads((OUT / 'pilot_discovery.json').read_text())
records = {}
for name in ['acquisition.json', 'acquisition_supplement.json']:
    records.update(json.loads((OUT / name).read_text()))
assert len(pilot['cases']) == 11
assert len({c['procurement_id'] for c in pilot['cases']}) == 11
by_path = {r['path']: r for r in records.values() if r.get('path')}
pdfs = [r for r in records.values() if r.get('format') == '.pdf']
extractions = {}
for record in pdfs:
    path = OUT / record['path']
    body = path.read_bytes()  # One bounded PDF at a time, never whole datasets.
    assert body.lstrip().startswith(b'%PDF'), record['path']
    assert len(body) == record['bytes'], record['path']
    assert hashlib.sha256(body).hexdigest() == record['sha256'], record['path']
    meta = OUT / 'metadata' / (path.stem + '_extraction.json')
    if meta.exists():
        result = json.loads(meta.read_text())
        assert result['pages_processed'] <= result['pages']
        for page in result['page_results']:
            assert (OUT / page['text_path']).exists()
        extractions[record['path']] = result
    del body

summary = {
    'selected_contract_records': 11,
    'selected_procurement_ids': 11,
    'selected_main_pdfs': sum(len(c['documents']) for c in pilot['cases']),
    'downloaded_pdf_urls': len(pdfs),
    'unique_pdf_content_hashes': len({r['sha256'] for r in pdfs}),
    'pdf_bytes': sum(r['bytes'] for r in pdfs),
    'recorded_request_urls': len(records),
    'http_status_counts': dict(collections.Counter(str(r.get('status')) for r in records.values())),
    'pdfs_with_extraction_metadata': len(extractions),
    'pages_in_acquired_pdfs_with_metadata': sum(x['pages'] for x in extractions.values()),
    'pages_extracted': sum(x['pages_processed'] for x in extractions.values()),
    'pdfs_fully_extracted': sum(x['pages'] == x['pages_processed'] for x in extractions.values()),
    'page_methods': dict(collections.Counter(p['method'] for x in extractions.values() for p in x['page_results'])),
    'unexamined_order_indicator_links': sum(c['unexamined_order_indicator_links'] for c in pilot['cases']),
    'complete_agreements_under_manual_gate': 0,
    'inspected_item_quantity_correspondences': 20,
    'agreements_with_inspected_quantity_correspondences': 5,
    'gold_labels': 0,
    'checks': '11 distinct IDs; every acquired PDF magic/size/SHA-256; existing extraction page files; source registry coverage',
}
assert summary['unexamined_order_indicator_links'] == 119

report = ROOT / 'docs/PARAGUAY_DNCP_FEASIBILITY_REPORT.md'
original = report.read_text()
marker = '<!-- DNCP_AUDIT_APPENDIX -->'
assert original.count(marker) == 1
lines = [
    '', '## Acquisition audit and actual source documents', '',
    'Generated from local manifests by `python3 scripts/dncp_pilot_audit.py`. '
    'The hashes below are **content** SHA-256 prefixes; URL-keyed filenames use a different hash. '
    'An extraction count means machine-readable/OCR text was produced, not that every field was manually validated.', '',
    '| Audit measure | Observed value |', '|---|---:|',
]
for label, key in [
    ('Selected contract records / distinct procurement IDs', 'selected_contract_records'),
    ('PDF URLs in main 11-case discovery', 'selected_main_pdfs'),
    ('All downloaded PDF URLs, including amendment/support files', 'downloaded_pdf_urls'),
    ('Distinct PDF content hashes', 'unique_pdf_content_hashes'),
    ('Downloaded PDF bytes', 'pdf_bytes'),
    ('Recorded public request URLs', 'recorded_request_urls'),
    ('PDFs with extraction metadata', 'pdfs_with_extraction_metadata'),
    ('PDFs with all pages extracted', 'pdfs_fully_extracted'),
    ('Pages in those acquired PDFs', 'pages_in_acquired_pdfs_with_metadata'),
    ('Pages extracted', 'pages_extracted'),
    ('Unexamined order indicator links', 'unexamined_order_indicator_links'),
    ('Complete agreements under the strict gate', 'complete_agreements_under_manual_gate'),
    ('Manually adjudicated gold labels', 'gold_labels'),
]:
    lines.append(f'| {label} | {summary[key]:,} |')
lines.extend(['', 'HTTP status counts: ' + json.dumps(summary['http_status_counts']) +
              '. Counts cover saved acquisition manifests, not an exhaustive server request log. '
              'Interrupted executions and cached reruns are not throughput measurements.', '',
              'Page extraction methods: ' + json.dumps(summary['page_methods']) + '.', ''])

source_rows = []
selected_paths = set()
for case in pilot['cases']:
    ident = case['procurement_id']
    lines.extend([f"### {ident} — {case['category']}", ''])
    if ident != '438570':
        lines.extend([f"[Official contract record]({case['contract_url']}).", ''])
    lines.extend(['| Source code | Actual file link | Extracted pages / total | Content SHA-256 prefix |',
                  '|---|---|---:|---|'])
    counts = collections.Counter()
    for document in case['documents']:
        path = document['path']; selected_paths.add(path)
        record = by_path[path]
        assert record['url'] == document['url']
        kind = 'E' if document['role'] == 'receipt_candidate' else 'C'
        counts[kind] += 1
        code = f'{ident}-{kind}{counts[kind]}'
        extraction = extractions.get(path)
        coverage = f"{extraction['pages_processed']} / {extraction['pages']}" if extraction else 'not extracted'
        # Role is a discovery heuristic; cleaning candidate was a contract in contents.
        label = 'Contract candidate' if kind == 'C' else 'Evidence bundle candidate'
        lines.append(f"| {code} | [{label}]({record['url']}) | {coverage} | `{record['sha256'][:16]}` |")
        source_rows.append({'code': code, 'procurement_id': ident, 'url': record['url'],
                            'path': path, 'sha256': record['sha256'], 'extraction': extraction})
    lines.append('')

amendment_codes = {}
for ident, prefix, code in [('442150', '14ad0', 'A1'), ('446987', 'b0c214', 'A1'),
                           ('446987', 'f92f455', 'A2')]:
    matches = [r for r in pdfs if pathlib.Path(r['path']).stem.startswith(prefix)]
    assert len(matches) == 1
    amendment_codes[matches[0]['path']] = f'{ident}-{code}'

lines.extend(['### Supplementary amendment and supporting documents', '',
              'A1/A2 denote documents whose amendment contents were inspected; S denotes supporting material, '
              'not an additional executed amendment. Working date assumptions are explained above.', '',
              '| Source code | Actual document URL | Extracted pages / total | Content SHA-256 prefix |',
              '|---|---|---:|---|'])
counter = 0
for record in pdfs:
    path = record['path']
    if path in selected_paths:
        continue
    counter += 1
    code = amendment_codes.get(path, f'S{counter}')
    extraction = extractions.get(path)
    coverage = f"{extraction['pages_processed']} / {extraction['pages']}" if extraction else 'not extracted'
    lines.append(f"| {code} | [Official PDF]({record['url']}) | {coverage} | `{record['sha256'][:16]}` |")
    source_rows.append({'code': code, 'url': record['url'], 'path': path,
                        'sha256': record['sha256'], 'extraction': extraction})

assert len(source_rows) == len(pdfs)
(OUT / 'feasibility_audit.json').write_text(json.dumps({'summary': summary, 'sources': source_rows}, indent=2))
report.write_text(original.split(marker)[0] + marker + '\n' + '\n'.join(lines) + '\n')
print(json.dumps(summary, indent=2))
