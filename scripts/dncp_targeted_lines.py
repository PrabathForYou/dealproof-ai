"""Extract bounded page-level candidates for local review. No automatic event totals."""
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from dncp_targeted import norm

UNIT = re.compile(r'\b(unidad(?:es)?|kilogramos?|kg|bolsas?|cajas?|litros?|raciones?|pares|equipos?)\b')
COUNT = re.compile(r'(?<![\d./-])\d+(?:[.,]\d+)*(?![\d./-])')
DATE = re.compile(r'\b\d{1,2}[-/.]\d{1,2}[-/.](?:20)?\d{2}\b')


def extract_pages(path, output, runtime_path):
    runtime = json.loads(runtime_path.read_text()) if runtime_path.exists() else {}
    pages = output.read_text(errors='replace').split('\f')
    records = []
    for page,text in enumerate(pages[:12],1):
        if page==len(pages) and not text.strip():
            continue
        method='embedded'
        if len(text.strip())<100 and runtime and page<=5:
            with tempfile.TemporaryDirectory() as tmp:
                prefix=str(Path(tmp)/'page')
                run=subprocess.run(['pdftoppm','-f',str(page),'-l',str(page),'-scale-to','1600','-singlefile','-png',str(path),prefix],capture_output=True,timeout=30)
                if run.returncode==0:
                    env=dict(os.environ,**{k:v for k,v in runtime.items() if k!='binary'})
                    env['OMP_THREAD_LIMIT']='1'
                    ocr=subprocess.run([runtime['binary'],prefix+'.png','stdout','-l','spa'],env=env,capture_output=True,timeout=45)
                    if ocr.returncode==0:
                        text=ocr.stdout.decode(errors='replace')
                        method='local_ocr'
        lines=[]
        for number,line in enumerate(text.splitlines(),1):
            folded=norm(line)
            units=UNIT.findall(folded)
            quantities=COUNT.findall(folded)
            dates=DATE.findall(folded)
            flags=[tag for tag,pattern in [('cumulative','acumulad|saldo anterior'),('partial','parcial'),
                   ('cancellation','anulad|cancelad'),('amendment','adenda|modificatorio'),
                   ('warning','intimacion|notificacion de demora'),('deadline','plazo|fecha limite')] if re.search(pattern,folded)]
            if units and quantities or dates or flags:
                lines.append(dict(line=number,text=line.strip(),numbers=quantities,units=units,dates=dates,flags=flags))
        records.append(dict(page=page,method=method,characters=len(text.strip()),lines=lines))
    return records


def match_lines(files,root):
    index={}
    matches=[]
    seen=set()
    for doc in files:
        role=doc['role']
        key=(role,doc['sha256'])
        if key in seen or 'lines' not in doc:
            continue
        seen.add(key)
        for page in json.loads((root/doc['lines']).read_text()):
            for line in page['lines']:
                if not line['units'] or not line['numbers']:
                    continue
                tokens=set(re.findall('[a-z]{4,}',norm(line['text'])))-set(line['units'])-{'cantidad','unidad','medida','total','precio','descripcion'}
                ref=dict(url=doc['url'],page=page['page'],line=line['line'])
                if role=='contract':
                    for token in tokens:
                        index.setdefault(token,[]).append(ref)
                elif role=='receipt':
                    candidates={tuple(r.items()) for t in tokens for r in index.get(t,[])}
                    matches.extend(dict(requirement=dict(r),receipt=ref) for r in sorted(candidates))
                    if len(matches)>=200:
                        return matches[:200]
    return matches
