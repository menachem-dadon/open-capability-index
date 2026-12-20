#!/usr/bin/env python3
"""Append reviewed normalized JSON evidence. Imports are always noncanonical."""
import json, argparse, pathlib
root=pathlib.Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('input',type=pathlib.Path);parser.add_argument('--apply',action='store_true',help='Append; dry run by default');args=parser.parse_args()
current=json.loads((root/'data/results.json').read_text())
models={m['id'] for m in json.loads((root/'data/models.json').read_text())}
benchmarks={b['id'] for b in json.loads((root/'data/benchmarks.json').read_text())}
sources=json.loads((root/'data/sources.json').read_text())
existing={r['id'] for r in current}
incoming=json.loads(args.input.read_text())
if not isinstance(incoming,list):raise SystemExit('Input must be a JSON array')
new=[]
for r in incoming:
    for k in ['id','model','benchmark','score','source','source_url','observed_at','version','protocol','effort','harness','metric','notes','verification']:
        if k not in r:raise SystemExit(f'Missing {k}: {r}')
    if r['id'] in existing:raise SystemExit('Duplicate result ID: '+r['id'])
    if r['model'] not in models or r['benchmark'] not in benchmarks:raise SystemExit('Unknown model or benchmark')
    if r['source'] not in sources or sources[r['source']]['url']!=r['source_url']:raise SystemExit('Unknown source or URL mismatch')
    if 'artificialanalysis.ai' in r['source_url'].lower():raise SystemExit('AA data is excluded')
    if not isinstance(r['score'],(float,int)) or isinstance(r['score'],bool) or not 0<=r['score']<=100:raise SystemExit('Invalid percentage')
    r.update(eligible=False,track='reported');existing.add(r['id']);new.append(r)
print(f'{len(new)} valid non-canonical records; '+('applying' if args.apply else 'dry-run only'))
if args.apply:(root/'data/results.json').write_text(json.dumps(current+new,indent=2,ensure_ascii=False)+'\n')
