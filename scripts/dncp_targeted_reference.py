"""Replay the two already collected 461580 documents through the line extractor."""
import json
import subprocess
from pathlib import Path

from dncp_targeted import OUT
from dncp_targeted_lines import extract_pages, match_lines


def main():
    prior=OUT.parent/'paraguay_dncp_round2'
    case=json.loads((prior/'cases/461580.json').read_text())
    files=[]
    for role,label in [('contract_candidate','contract'),('receipt_candidate','receipt')]:
        doc=next(d for d in case['documents'] if d['role']==role)
        path=prior/doc['path']
        import hashlib
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        native=OUT/'text'/f'{digest}.txt'
        dest=OUT/'text'/f'{digest}_lines.json'
        subprocess.run(['pdftotext','-layout','-l','12',str(path),str(native)],check=True)
        pages=extract_pages(path,native,prior/'tools/runtime_env.json')
        dest.write_text(json.dumps(pages,ensure_ascii=False))
        files.append(dict(role=label,sha256=digest,url=doc['url'],lines=str(dest.relative_to(OUT))))
    pairs=match_lines(files,OUT)
    (OUT/'reference_replay.json').write_text(json.dumps(dict(files=files,candidates=pairs),indent=2))
    print(len(pairs),'candidate pairs for the positive reference')


if __name__=='__main__':
    main()
