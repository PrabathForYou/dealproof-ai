"""Fetch a small batch of buyer-published audit bundles and OCR selected pages locally."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit

from dncp_reverse import DEST
from dncp_targeted import OUT


def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('url')
    arg.add_argument('--pages',nargs='+',type=int,required=True)
    args=arg.parse_args()
    if len(args.pages)>12 or min(args.pages)<1:
        arg.error('Select one to twelve positive page numbers')
    parts=urlsplit(args.url)
    if parts.scheme!='https' or parts.hostname not in ('www.mic.gov.py','www.mef.gov.py') or not parts.path.lower().endswith('.pdf'):
        arg.error('Expected an official MIC or MEF PDF')
    key=hashlib.sha256(args.url.encode()).hexdigest()
    folder=DEST/key
    folder.mkdir(exist_ok=True)
    pdf=folder/'source.pdf'
    if not pdf.exists():
        temp=folder/'source.part'
        subprocess.run(['curl','--fail','--silent','--show-error','--location','--max-time','90','--max-filesize','16000000',args.url,'-o',str(temp)],check=True)
        subprocess.run(['pdfinfo',str(temp)],capture_output=True,check=True)
        temp.replace(pdf)
        time.sleep(1)
    config=json.loads((OUT.parent/'paraguay_dncp_round2/tools/runtime_env.json').read_text())
    env=dict(os.environ,OMP_THREAD_LIMIT='1')
    env.update({k:v for k,v in config.items() if k!='binary'})
    for n in args.pages:
        dest=folder/f'p{n}.txt'
        if dest.exists():
            continue
        with tempfile.TemporaryDirectory() as tmp:
            prefix=str(Path(tmp)/'page')
            subprocess.run(['pdftoppm','-f',str(n),'-l',str(n),'-scale-to','1900','-singlefile','-png',str(pdf),prefix],capture_output=True,check=True)
            result=subprocess.run([config['binary'],prefix+'.png','stdout','-l','spa'],env=env,capture_output=True,check=True,timeout=45)
            dest.write_bytes(result.stdout)
    (folder/'source.json').write_text(json.dumps(dict(url=args.url,sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),
        pages=sorted(int(p.stem[1:]) for p in folder.glob('p*.txt'))),indent=2))


if __name__=='__main__':
    main()
