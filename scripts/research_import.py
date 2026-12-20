#!/usr/bin/env python3
"""Reproducible research import from frozen public source downloads. See docs/research-rc2.md.
Usage: python scripts/research_import.py /path/to/frozen-source-directory
Requires pandas and lxml. Imports observations, never estimated scores.
"""
import csv, hashlib, json, re, sys
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone
from lxml import html
import pandas as pd

P=Path(sys.argv[1]); D=Path(__file__).resolve().parents[1]/'data'
def load(f): return json.loads((D/(f+'.json')).read_text())
def save(f,v): (D/(f+'.json')).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
B=load('benchmarks'); M=load('models'); S=load('sources'); R=load('results'); V=load('providers'); meth=load('methodology')
bm={b['id']:b for b in B}; mm={m['id']:m for m in M}; vp={v['name']:v for v in V}
# Clear previously imported rows for idempotence.
R=[r for r in R if not r['source'].startswith('rc2-')]
def slug(s): return re.sub(r'[^a-z0-9]+','-',str(s).lower()).strip('-')
orgmap={'Google DeepMind':'Google','Google DeepMind,Google':'Google','Meta AI':'Meta','Moonshot':'Moonshot AI','Mistral AI':'Mistral','Mistral AI,Nvidia':'Mistral','Z.ai (Zhipu AI)':'Z.ai / Zhipu','Z.ai (Zhipu AI),Tsinghua University':'Z.ai / Zhipu','Thinking Machines':'Thinking Machines Lab','Nvidia':'NVIDIA','Xiaomi Corp':'Xiaomi','Technology Innovation Institute':'TII','Qwen':'Alibaba','Microsoft Research':'Microsoft','DeepSeek,Peking University':'DeepSeek','ByteDance':'ByteDance','Z.ai':'Z.ai / Zhipu','Z-AI':'Z.ai / Zhipu','Zhipu AI':'Z.ai / Zhipu','Minimax':'MiniMax','deepseek':'DeepSeek','mistral':'Mistral','MoonshotAI':'Moonshot AI','TII UAE':'TII','openbmb':'OpenBMB'}
# These aliases are identical model labels with punctuation/format variations, not different releases.
aliases={'mistral-large-4':'mistral-large-4-0','mistral-large-4-preview':'mistral-large-4-preview','qwen-3-8-27b':'qwen3-8-27b','amazon-ergo':'amazon-ergo-1-0','claude-4-5-opus':'claude-opus-4-5','claude-4-6-opus':'claude-opus-4-6','claude-4-5-sonnet':'claude-sonnet-4-5','claude-4-6-sonnet':'claude-sonnet-4-6','qwen4-max':'qwen4-max','gpt-4o':'gpt-4o'}
def model(name,org,access='unknown',source='',release=None,forced=None):
 org=orgmap.get(org,org); i=forced or aliases.get(slug(name),slug(name))
 if not i or not org: return None
 if i in mm and mm[i]['provider']!=org: i=slug(org)+'-'+i
 if org not in vp:
  v={'name':org,'family':org,'color':'#'+hashlib.sha256(org.encode()).hexdigest()[:6]};V.append(v);vp[org]=v
 if i not in mm:
  m={'id':i,'name':name,'provider':org,'access':access,'status':'catalogued','source':source};M.append(m);mm[i]=m
 m=mm[i]
 if m['status']=='watchlist':m['status']='catalogued';m['source']=source
 if access!='unknown': m['access']=access
 if release and re.fullmatch(r'\d{4}-\d{2}-\d{2}',release):m.setdefault('released',release)
 return i
def source(i,name,url,file,note,typ='independent'):
 S[i]={'name':name,'url':url,'type':typ,'note':note,'retrieved_at':'2026-12-20','snapshot_sha256':hashlib.sha256((P/file).read_bytes()).hexdigest()}
def benchmark(i,name,cat,url,version,desc,openness='public',canonical=None):
 if i not in bm:
  b={'id':i,'name':name,'category':cat,'weight':0,'url':url,'version':version,'description':desc,'openness':openness,'canonical':None};B.append(b);bm[i]=b
 b=bm[i]; b.update(version=version,description=desc,openness=openness)
 if canonical:b['canonical']={'track':'maximum','protocol':canonical,'metric':'pass_rate','version':version,'note':'Candidate research protocol. Different model-native thinking budgets are not compute-matched.'}
def add(mid,bid,sc,score,run,protocol,effort='reported',harness='none',date='2026-12-20',eligible=False,notes='',**kw):
 if not mid or not 0<=float(score)<=100:return
 r={'id':sc+'--'+slug(run)+'--'+bid+'--'+mid,'model':mid,'benchmark':bid,'score':round(float(score),8),'source':sc,'source_url':S[sc]['url'],'observed_at':date,'version':bm[bid]['version'],'protocol':protocol,'effort':effort,'harness':harness,'metric':'pass_rate','verification':S[sc]['type'],'track':'maximum','eligible':eligible,'notes':notes,**kw}
 R.append(r);return r
def infer(name): 
 n=name.lower()
 for patterns,o in [('claude','Anthropic'),('gpt|^o[134](-|$)','OpenAI'),('gemini|gemma|palm','Google'),('grok','xAI'),('llama|muse','Meta'),('mistral|mixtral|ministral|codestral','Mistral'),('deepseek','DeepSeek'),('kimi','Moonshot AI'),('qwen|qwq|qvq','Alibaba'),('glm','Z.ai / Zhipu'),('minimax','MiniMax'),('phi','Microsoft'),('granite','IBM'),('yi-','01.AI'),('command','Cohere'),('internlm','Shanghai AI Laboratory'),('nemotron','NVIDIA'),('jamba','AI21'),('inkling','Thinking Machines Lab'),('step-','StepFun'),('solar','Upstage'),('mimo','Xiaomi'),('doubao|seed-','ByteDance'),('hy4|hunyuan','Tencent'),('ernie','Baidu'),('nova|ergo','Amazon'),('olmo','Ai2'),('falcon','TII'),('sonar','Perplexity'),('starcoder','BigCode'),('lfm','Liquid AI'),('wizard','Microsoft'),('dbrx','Databricks'),('vicuna','LMSYS'),('ex_aone|exaone','LG AI Research')]:
  if re.search(patterns,n):return o
 return ''
# Epoch source: only mean_score (direct measured result), not "Best score across scorers".
meta=pd.read_csv(P/'epoch/model_metadata.csv').fillna('').drop_duplicates('model_version').set_index('model_version')
epoch_specs=[
 ('gpqa_diamond','gpqa','GPQA Diamond · Epoch','knowledge','gpqa-diamond','Diamond, Epoch post-2026-02-20','epoch-gpqa-2026-02-20','2026-02-20',True),
 ('simpleqa_verified','simpleqa-verified','SimpleQA Verified · Epoch','factual','simpleqa-verified','Verified, Epoch anti-abstention 2026-08-27','epoch-simpleqa-2026-08-27','2026-08-27',True),
 ('otis_mock_aime_2024_2025','otis-aime','OTIS Mock AIME 2024–25','reasoning','otis-mock-aime-2024-2025','45 tasks, Epoch','epoch-otis-aime',None,False),
 ('math_level_5','epoch-math-level5','MATH Level 5 · Epoch','reasoning','math-level-5','Epoch Level 5 split','epoch-math-level5',None,False),
 ('swe_bench_verified','swe-verified','SWE-bench Verified · Epoch','coding','swe-bench-verified','Epoch reported SWE Verified','epoch-swe-verified',None,False)]
effort_order={'max':90,'xhigh':80,'high':70,'medium':50,'low':30,'minimal':15,'none':10,'unknown':0}
for fn,bid,title,cat,urlid,version,protocol,cutoff,core in epoch_specs:
 file='epoch/'+fn+'.csv'
 if not (P/file).exists():continue
 url='https://epoch.ai/benchmarks/'+urlid; sc='rc2-epoch-'+fn
 source(sc,'Epoch AI — '+title,'https://epoch.ai/benchmarks/use-this-data',file,'Epoch AI, Capabilities & benchmarking. CSV archive retrieved 2026-12-20, CC BY for Epoch-authored observations. Benchmark-specific page: '+url+'; archive https://epoch.ai/data/benchmark_data.zip')
 benchmark(bid,title,cat,url,version,'Direct independent mean_score, retaining score uncertainty, run ID, serving configuration and date.',canonical=protocol if core else None)
 legacy=bid+'-epoch-legacy'
 if cutoff:benchmark(legacy,title+' · legacy protocol',cat,url,'Before '+cutoff,'Earlier Epoch protocol; not comparable to current canonical candidate.')
 candidates=defaultdict(list)
 for _,r in pd.read_csv(P/file).iterrows():
  raw=str(r['Model version']); date=str(r['Started at'])[:10]
  if raw not in meta.index or pd.isna(r['mean_score']) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',date):continue
  a=meta.loc[raw];name=a.model_group;org=a.organization
  if not name or not org:continue
  access='open_weights' if 'Open weights' in a.accessibility else 'proprietary' if 'API' in a.accessibility else 'unknown'
  force=None
  if 'fallback' in raw: name+=' (fallback)';force=slug(name)
  elif 'hy4-fp8-modal' in raw: name+=' (FP8 Modal)';force=slug(name)
  mid=model(name,org,access,url,str(a.date),force)
  effort=raw.rsplit('_',1)[-1] if '_' in raw else 'unspecified'
  e_rank=effort_order.get(effort,65 if re.fullmatch(r'\d+K',effort) else 5)
  if re.fullmatch(r'\d+K',effort):e_rank=60+min(int(effort[:-1]),25)/10
  old=cutoff and date<=cutoff
  b=legacy if old else bid; pr=protocol+'-legacy' if old else protocol
  extra={'source_model_version':raw,'run_url':str(r['Log viewer']),'started_at':str(r['Started at'])}
  if pd.notna(r['stderr']):extra['standard_error']=round(float(r['stderr'])*100,6)
  rr=add(mid,b,sc,r['mean_score']*100,str(r['id']),pr,effort,'Epoch Inspect',date,notes='Published direct mean_score; model version '+raw+'; no score selection.',**extra)
  if rr and core and not old and effort!='unknown':candidates[mid].append((e_rank,str(r['Started at']),raw,str(r['id']),rr))
 for mid,rows in candidates.items(): max(rows,key=lambda a:a[:4])[-1]['eligible']=True

# MathArena: fixed September competition; scores marked predicted are excluded.
for f,comp,label in [('math-sep.json','arxiv--september','September 2026'),('math-oct.json','arxiv--october','October 2026'),('math-nov.json','arxiv--november','November 2026'),('math-aime26.json','aime-2026','AIME 2026')]:
 if f=='math-aime26.json':continue # separate exact competition route not verified
 bid='matharena-fixed' if f=='math-sep.json' else 'matharena-'+comp.split('--')[1]+'-2026'
 url='https://matharena.ai/?comp='+comp; sc='rc2-matharena-'+comp; pr='matharena-'+comp+'-observed'
 source(sc,'MathArena — arXiv '+label,url,f,'Published fixed competition table; no predicted values. Potential contamination flag is retained. MathArena public problem/result links at source.', 'benchmark')
 benchmark(bid,'MathArena · arXiv '+label,'reasoning',url,'arXiv '+label+' fixed competition','Reported accuracy on a fixed competition; flagged post-release models may have seen tasks. No expected-performance imputation.',canonical=pr if bid=='matharena-fixed' else None)
 candidates=defaultdict(list)
 h=html.fromstring(json.loads((P/f).read_text())['table'])
 for tr in h.xpath('//tr[@data-config]'):
  td=tr.xpath('./td')
  if len(td)<4 or td[3].get('data-predicted')!='no':continue
  text=lambda el:' '.join(el.text_content().split())
  name=text(td[1]).replace('⚠️','').strip(); org=text(td[2]); score=re.search(r'([\d.]+)%',text(td[3]))
  if not score:continue
  match=re.search(r'\s*\(([^()]*)\)$',name);eff=match[1] if match else 'reported'; clean=name[:match.start()] if match else name
  # DSH is an explicit different harness; retain but never use it as canonical.
  if 'DSH' in eff:force=slug(clean)+'-dsh';clean+=' (DSH)'
  else:force=None
  aid=aliases.get(slug(clean),slug(clean)); access='unknown'
  mid=model(clean,org,access,url,forced=force)
  ci=re.search(r'±\s*([\d.]+)%',text(td[3]));flag=bool(td[1].xpath('.//span[contains(@class,"contamination-warning")]'))
  rr=add(mid,bid,sc,score[1],tr.get('data-config'),pr,eff,'MathArena evaluator',notes=('Potential contamination: release after competition. ' if flag else '')+'Observed score, not predicted. Effort and model config as reported.',reported_ci=float(ci[1]) if ci else None,contamination_warning=flag,source_model_version=tr.get('data-config'),run_url='https://matharena.ai'+td[1].xpath('.//a')[0].get('href'))
  if rr and bid=='matharena-fixed' and not force:candidates[mid].append((effort_order.get(eff,5),tr.get('data-config'),rr))
 for mid,rows in candidates.items():max(rows,key=lambda x:x[:2])[-1]['eligible']=True

# Separate recent official SWE-bench agent/system observations, no canonical model-only ranking.
file='swe.json'; url='https://www.swebench.com/'; sc='rc2-swe-maintainer'
source(sc,'SWE-bench maintainers — public leaderboards',url,file,'Public score records; benchmark data/leaderboards JSON in SWE-bench/swe-bench.github.io. Preserve agent and check status; noncanonical. Only aggregate scores copied.','benchmark')
for board in json.loads((P/file).read_text())['leaderboards']:
 if board['name'] not in ('Verified','Multilingual','Lite','Multimodal'):continue
 bid='swe-verified-board' if board['name']=='Verified' else 'swe-board-'+slug(board['name'])
 benchmark(bid,'SWE-bench '+board['name']+' · systems','coding',url,board['name']+' official leaderboard','System observations; harness/revision differ and unchecked submissions remain explicitly labeled.')
 for r in board['results']:
  name=r.get('model_display');org=r.get('model_org')
  if not name or not org or not isinstance(r.get('resolved'),(int,float)):continue
  mid=model(name,org,'open_weights' if r.get('os_model') else 'unknown',url)
  add(mid,bid,sc,r['resolved'],r['folder'],'swe-'+slug(board['name'])+'-'+slug(r.get('agent') or 'unknown'),str(r.get('reasoning_effort') or 'unspecified'),str(r.get('agent') or 'unknown'),str(r.get('date') or '2026-12-20')[:10],notes='Official board entry; '+('maintainer checked' if r.get('checked') else 'not marked checked')+'. '+str(r.get('warning') or ''),source_model_version=name,submission=r['folder'])

# LiveBench v1 fixed dated public task scores. Reasoning is mean of exact four official tasks.
file='livebench1.csv';url='https://github.com/LiveBench/livebench.github.io';sc='rc2-livebench-v1'
source(sc,'LiveBench v1 — dated public table',url,file,'table_2026_06_25.csv and categories_2026_06_25.json. Fixed public release, task columns averaged equally within category. Exact model identifiers retained.','benchmark')
cats=json.loads((P/'livecats').read_text())
for cat,cols in cats.items():
 bid='livebench-v1-'+slug(cat); benchmark(bid,'LiveBench v1 · '+cat,'reasoning' if cat in ('Reasoning','Mathematics') else 'coding' if 'Coding' in cat else 'work',url,'2026-06-25 table','Mean of exact tasks: '+', '.join(cols)+'. Historical release, not LiveBench 2.0.')
 for r in csv.DictReader((P/file).open()):
  name=r['model'];org=infer(name)
  if not org:continue
  try:score=sum(float(r[c]) for c in cols)/len(cols)
  except (TypeError,ValueError,KeyError):continue
  # Source ID is deliberately separate from a normally named model if dated or effort config differs.
  mid=model(name,org,'unknown',url)
  add(mid,bid,sc,score,name,'livebench-v1-2026-06-25-'+slug(cat),'source configuration','LiveBench',notes='Equal task mean; exact source model ID.',source_model_version=name)

# LiveCodeBench: fixed common full question set (only models with complete observation coverage).
file='livecode.json';url='https://livecodebench.github.io/leaderboard.html';sc='rc2-livecode'
source(sc,'LiveCodeBench official public observations',url,file,'Public leaderboard performances JSON. Fixed intersection of task IDs across all displayed models with ≥95% of largest observed task count; aggregate pass@1. No missing-as-zero.','benchmark')
d=json.loads((P/file).read_text()); by=defaultdict(dict)
for r in d['performances']:
 if isinstance(r.get('pass@1'),(int,float)):by[r['model']][r['question_id']]=r['pass@1']
mx=max(map(len,by.values())); complete={m:x for m,x in by.items() if len(x)>=mx*.95}; common=set.intersection(*(set(x) for x in complete.values()))
bid='livecode-public-fixed'; taskhash=hashlib.sha256('\n'.join(sorted(common)).encode()).hexdigest()
if common:
 benchmark(bid,'LiveCodeBench · common public task set','coding',url,f'{len(common)} task IDs, {taskhash[:12]}','Exact intersection of well-covered official model observations; pass@1 equal task mean. Not labeled release_v6.')
 for name,vals in complete.items():
  org=infer(name)
  if not org:continue
  mid=model(name,org,'unknown',url);add(mid,bid,sc,sum(vals[q] for q in common)/len(common),name,'livecode-common-'+taskhash[:12],harness='LiveCodeBench',notes=f'Complete common set of {len(common)} tasks; exact source model name.',source_model_version=name,task_count=len(common),task_ids_sha256=taskhash)

# LongBench V2 official table (CoT and direct runs kept separate).
file='longbench.html';url='https://longbench2.github.io/';sc='rc2-longbench'
source(sc,'LongBench V2 official leaderboard',url,file,'Published overall accuracy, distinguishing direct and chain-of-thought columns. Historical data.','benchmark')
benchmark('longbench2','LongBench V2','context',url,'V2 official leaderboard','Reported overall accuracy, separate direct/CoT protocol; no model-only ranking.')
for tr in html.parse(str(P/file)).xpath('//tr')[2:]:
 vals=[' '.join(td.text_content().split()) for td in tr.xpath('./th|./td')]
 if len(vals)<8:continue
 name=vals[1].split('🧠')[0].split('👁')[0].strip();org=infer(name)
 if not org:continue
 # provider suffixes are often part of an embedded link; use first model link text if available
 td=tr.xpath('./td')
 if len(td)>1:
  a=td[1].xpath('.//a')
  if a:name=' '.join(a[0].text_content().split()).replace('🧠','').strip()
 mid=model(name,org,'unknown',url)
 for col,pr in [(5,'direct'),(6,'cot')]:
  try:v=float(vals[col])
  except ValueError:continue
  add(mid,'longbench2',sc,v,name+'-'+pr,'longbench2-'+pr,pr,'LongBench V2',notes='Official table, historical result.',source_model_version=name)

# MMLU-Pro official README table, historical, separately reported.
file='mmlu.md';url='https://github.com/TIGER-AI-Lab/MMLU-Pro';sc='rc2-mmlu'
source(sc,'MMLU-Pro authors — public README table',url,file,'Historical published aggregate scores; no new-run comparability asserted.','benchmark')
benchmark('mmlu-pro','MMLU-Pro','knowledge',url,'Official README table','Historical benchmark reported results, prompt differences not verified.')
for ln in (P/file).read_text().splitlines():
 m=re.match(r'^\|\s*([^|]+?)\s*\|\s*(\d+(?:\.\d+)?)\s*\|\s*$',ln)
 if m and infer(m[1]):add(model(m[1],infer(m[1]),'unknown',url),'mmlu-pro',sc,float(m[2]),m[1],'mmlu-pro-readme',harness='reported',notes='Historical official README aggregate.')

# BFCL v4 official overall CSV: distinguish native function call / prompt and keep exact IDs.
file='bfcl-overall.csv'; url='https://gorilla.cs.berkeley.edu/leaderboard.html'; sc='rc2-bfcl'
source(sc,'Berkeley Function Calling Leaderboard V4',url,file,'Direct official data_overall.csv; FC, prompt, thinking variants differ. Reported overall only; historical board.','benchmark')
for r in csv.DictReader((P/file).open()):
 name=r.get('Model',''); org=r.get('Organization') or infer(name)
 try:score=float(r['Overall Acc'].strip('%'))
 except (ValueError,KeyError):continue
 effort='thinking' if 'thinking' in name.lower() else 'reported'
 mode='FC' if re.search(r'\(FC',name,re.I) else 'Prompt' if 'prompt' in name.lower() else 'unspecified'
 mid=model(name,org,'proprietary' if r.get('License')=='Proprietary' else 'unknown',url)
 add(mid,'bfcl-v4',sc,score,name,'bfcl-v4-'+mode.lower(),effort,'BFCL official',notes='Official overall accuracy; exact model and calling mode.',source_model_version=name)

# RULER fixed length scores: use HF repository identity where available, no averaging over missing lengths.
file='ruler.md';url='https://github.com/NVIDIA/RULER';sc='rc2-ruler'
source(sc,'NVIDIA RULER official table',url,file,'Published per-context-length scores; fixed lengths compared separately, no extrapolation.','benchmark')
for length,col in [('32K',6),('128K',8)]:
 bid='ruler-'+length.lower()
 benchmark(bid,'RULER · '+length,'context',url,'Official '+length+' table','Fixed context length; historical official scores. No incomplete length averages.')
 for ln in (P/file).read_text().splitlines():
  match=re.match(r'^\|?\[([^]]+)\]\((https?://.+?)\)\s*(.*?)\|(.+)$',ln)
  if not match:continue
  name=match[1].strip('*')+' '+match[3].strip();link=match[2]
  if 'huggingface.co/' in link:
   # Use repository name to disambiguate Llama 8B vs 70B, Yi etc.
   name=link.split('huggingface.co/',1)[1].split('/')[-1]
  org=infer(name) or infer(match[1]); vals=[match[1]]+match[4].split('|')
  if not org or len(vals)<=col:continue
  try:score=float(re.sub(r'<[^>]*>','',vals[col]).strip())
  except ValueError:continue
  mid=model(name,org,'unknown',link)
  add(mid,bid,sc,score,name+'-'+length,'ruler-'+length.lower(),harness='RULER',notes='Fixed context length; no interpolation.',source_model_version=name)

# Fixed profiles retain the original absolute weights. Full 20-column index stays unchanged.
meth.update(version='1.0-rc2',status='research',headline_panel=['gpqa','simpleqa-verified','spreadsheet-v2','matharena-fixed'],profiles={'recent':['spreadsheet-v2','matharena-fixed'],'knowledge':['gpqa','simpleqa-verified']},notes='Research headline uses a fixed 25-point subset of the original 100 points, normalized only for complete panel coverage. No full OCI production score. MathArena potential contamination is flagged; different native thinking budgets are not compute matched.')
# One row per unique source observation; duplicate submissions fail canonical validation, keep exact first if identical ID.
uniq={}
for r in R:
 if r['id'] in uniq:
  if r['eligible'] and not uniq[r['id']]['eligible']:uniq[r['id']]=r
 else:uniq[r['id']]=r
R=list(uniq.values())
for k,val in [('benchmarks',B),('models',M),('providers',V),('results',R),('sources',S),('methodology',meth)]:save(k,val)
print('records',len(M),len(V),len(B),len(R),'covered models',len({r['model'] for r in R}),'benchmarks with observations',len({r['benchmark'] for r in R}))
for label,part in [('headline',meth['headline_panel']),*meth['profiles'].items()]:
 by=defaultdict(dict)
 for r in R:
  if r['eligible'] and r['benchmark'] in part:by[r['model']][r['benchmark']]=r['score']
 rank=sorted([(sum(bm[b]['weight']*rs[b] for b in part)/sum(bm[b]['weight'] for b in part),mm[m]['name']) for m,rs in by.items() if set(rs)==set(part)],reverse=True)
 print(label,len(rank),rank[:30])
