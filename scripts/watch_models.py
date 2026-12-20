#!/usr/bin/env python3
"""Public model-card discovery review queue, never automatic scores."""
import json, urllib.request, urllib.parse, argparse, pathlib, datetime, time
ROOT=pathlib.Path(__file__).resolve().parents[1]
ORGS=['deepseek-ai','moonshotai','Qwen','zai-org','MiniMaxAI','mistralai','google','meta-llama','microsoft','CohereLabs','ibm-granite','stepfun-ai','inclusionAI','XiaomiMiMo','upstage','LGAI-EXAONE','OpenBMB','Nanbeige','nvidia','allenai','tiiuae','LiquidAI','dicta-il','swiss-ai']
p=argparse.ArgumentParser();p.add_argument('--limit',type=int,default=8);p.add_argument('--out',default='review-queue.json');a=p.parse_args()
urls={m.get('source') for m in json.loads((ROOT/'data/models.json').read_text())}
records=[];errors=[]
for org in ORGS:
    q=urllib.parse.urlencode({'author':org,'sort':'createdAt','direction':'-1','limit':a.limit,'full':'true'})
    try:
        req=urllib.request.Request('https://huggingface.co/api/models?'+q,headers={'User-Agent':'OpenCapabilityIndex/0.1 (public model review queue)'})
        with urllib.request.urlopen(req,timeout=15) as response:items=json.load(response)
        for m in items:
            ident=m.get('id') or m.get('modelId')
            if not ident:continue
            url='https://huggingface.co/'+ident
            if url in urls:continue
            records.append({'model_id':ident,'source_url':url,'created_at':m.get('createdAt'),'pipeline_tag':m.get('pipeline_tag'),'status':'needs_review'})
    except Exception as ex:errors.append({'org':org,'error':str(ex)})
    time.sleep(.25)
out={'generated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'candidates':records,'errors':errors,'disclaimer':'Unreviewed candidates; not necessarily new releases; no benchmark scores asserted.'}
pathlib.Path(a.out).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(f'{len(records)} candidates; {len(errors)} source errors')
if len(errors)==len(ORGS):raise SystemExit('No source succeeded')
