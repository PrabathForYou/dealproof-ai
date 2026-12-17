"""Record reviewed source lines and active review time in a local SQLite ledger."""
import argparse
import datetime as dt
import json
import sqlite3
import time
from pathlib import Path
from urllib.parse import urlparse

from dncp_targeted import OUT

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions(contract TEXT PRIMARY KEY, started REAL);
CREATE TABLE IF NOT EXISTS effort(contract TEXT, seconds REAL);
CREATE TABLE IF NOT EXISTS pairs(contract TEXT, obligation TEXT, event TEXT,
    data TEXT, PRIMARY KEY(contract,obligation,event));
"""


def record(db, file):
    lines = json.loads(Path(file).read_text())
    if not isinstance(lines,list) or not lines:
        raise ValueError('Expected a nonempty JSON array')
    for row in lines:
        for side in ('requirement','acceptance'):
            src = row[side]
            if (not src['description'] or not src['unit'] or
                    isinstance(src['quantity'],bool) or not isinstance(src['quantity'],(int,float))
                    or not 0 < src['quantity'] < float('inf') or not src['page']
                    or urlparse(src['url']).hostname != 'www.contrataciones.gov.py'):
                raise ValueError(f'Incomplete {side} evidence')
        if row['requirement']['url']==row['acceptance']['url']:
            raise ValueError('Independent source documents required')
        dt.date.fromisoformat(row['acceptance']['date'])
        if row['event_kind'] not in ('individual','cumulative','duplicate','uncertain'):
            raise ValueError('Unknown event kind')
        if row.get('deadline'):
            dt.date.fromisoformat(row['deadline'])
            if not all(row.get(k) for k in ('rule_url','rule_locator','trigger_reference')):
                raise ValueError('Missing rule or trigger provenance')
        db.execute('INSERT OR REPLACE INTO pairs VALUES(?,?,?,?)',
                   (row['contract'],row['obligation'],row['event'],json.dumps(row,ensure_ascii=False)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command',required=True)
    for action in ('start','stop'):
        commands.add_parser(action).add_argument('contract')
    commands.add_parser('import').add_argument('file')
    commands.add_parser('summary')
    args = parser.parse_args()
    with sqlite3.connect(OUT/'review.sqlite') as db:
        db.executescript(SCHEMA)
        if args.command=='import':
            record(db,args.file)
        elif args.command=='start':
            db.execute('INSERT INTO sessions VALUES(?,?)',(args.contract,time.time()))
        elif args.command=='stop':
            started = db.execute('SELECT started FROM sessions WHERE contract=?',(args.contract,)).fetchone()
            if not started:
                parser.error('No open review session for this contract')
            db.execute('INSERT INTO effort VALUES(?,?)',(args.contract,time.time()-started[0]))
            db.execute('DELETE FROM sessions WHERE contract=?',(args.contract,))
        else:
            for contract,n in db.execute('SELECT contract,count(*) FROM pairs GROUP BY contract'):
                print(contract,n,'reviewed item/event pairs')
            print('timed review seconds',db.execute('SELECT sum(seconds) FROM effort').fetchone()[0])


if __name__=='__main__':
    main()
