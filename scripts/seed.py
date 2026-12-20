"""Reproduce the initial hand-curated snapshot. No web access required.
The values transcribed here originate from the linked public sources.
This script is a historical bootstrap only; it must NOT overwrite live data.
"""
import json, re, pathlib, datetime
ROOT=pathlib.Path(__file__).resolve().parents[1]
D=ROOT/'data'
DATE='2026-12-20'
categories=[
 ('coding','Coding & development','תכנות ופיתוח',20),
 ('agents','Agentic capability','סוכנים וכלים',20),
 ('reasoning','Reasoning & mathematics','חשיבה ומתמטיקה',18),
 ('knowledge','Knowledge & science','ידע ומדע',15),
 ('work','Instruction & practical work','הנחיות ועבודה מעשית',12),
 ('factual','Factual accuracy','דיוק עובדתי',5),
 ('context','Long context','הקשר ארוך',5),
 ('languages','Multilingual','רב־לשוניות',5),
]
benchmarks=[]
def bench(id,name,cat,weight,url,description,version='Unpinned',openness='review',protocol=None):
    benchmarks.append(dict(id=id,name=name,category=cat,weight=weight,url=url,description=description,version=version,openness=openness,canonical=protocol))
bench('swe-pro-v2','SWE-bench Pro V2 · Public','coding',8,'https://labs.scale.com/leaderboard/swe_bench_pro_public_v2?tab=full','Repository-scale software engineering; only the public full split is eligible. HARD-51 is separate.','V2 public full, 642 tasks','public',None)
bench('livecode-v6','LiveCodeBench','coding',7,'https://livecodebench.github.io/leaderboard.html','Time-windowed code generation. Fixed release, scenario and date window required.','release_v6','public',None)
bench('multi-swe','Multi-SWE-bench','coding',5,'https://multi-swe-bench.github.io/','Software repair across multiple programming languages; exact split and harness required.','Full','public',None)
bench('terminal-41','Terminal-Bench 4.1','agents',8,'https://hub.harborframework.com/orgs/terminal-bench/datasets/terminal-bench','Terminal tasks; official board reports model-agent systems, so harnesses and revisions must not be pooled into the OCI model score.','4.1 (board; revision per run required)','public',None)
bench('bfcl-v4','BFCL V4','agents',5,'https://gorilla.cs.berkeley.edu/leaderboard','Function calling and multi-step tool use. Native FC and prompt-based runs are distinct.','V4 / f7cf735','public',None)
bench('tau2','τ²-Bench','agents',4,'https://github.com/sierra-research/tau2-bench','Conversation and tool interaction. Fixed domain mixture and simulator required.','V2, exact domains required','public',None)
bench('browsecomp','BrowseComp','agents',3,'https://openai.com/index/browsecomp/','Web research with fixed tools, search snapshot and answer checker.','Original 1,266 tasks','public',None)
bench('matharena-fixed','MathArena · fixed competition set','reasoning',9,'https://matharena.ai/','Only observed results on the same predeclared competition mix. The expected-performance aggregate imputes missing scores and is excluded.','Competition set pending pilot','review',None)
bench('arc2-public','ARC-AGI-2 · public evaluation','reasoning',5,'https://github.com/arcprize/ARC-AGI-2','Public evaluation tasks only; official semi-private/private board results are excluded.','120 public evaluation tasks','public',None)
bench('livebench-reason','LiveBench V1 · Reasoning','reasoning',4,'https://github.com/LiveBench/LiveBench','Frozen public V1 reasoning. V2 has private scored tasks and cannot replace it.','v1-final','public',None)
bench('hle-diamond-text','HLE-Diamond · text only','knowledge',6,'https://huggingface.co/datasets/cais/hle-diamond','Only text-only split with public reproducible grader; published full mixed-modality scores are separate.','Text-only subset, judge audit pending','review',None)
bench('gpqa','GPQA Diamond','knowledge',5,'https://github.com/idavidrein/gpqa','Graduate-level science questions; full split, prompt, grader and run configuration required.','Diamond','public',None)
bench('mmlu-pro','MMLU-Pro','knowledge',4,'https://github.com/TIGER-AI-Lab/MMLU-Pro','Professional knowledge and reasoning, exact prompt and shots must match.','Full','public',None)
bench('spreadsheet-v2','SpreadsheetBench 2 Verified','work',6,'https://spreadsheetbench.github.io/leaderboard/','Exact 247 task Excel subset. Pass rate from published task outcomes; mini-swe-agent and model-native maximum effort.','V2 Verified, 247 tasks','public',{'track':'maximum','protocol':'spreadsheet-v2-excel-mini-swe-max','metric':'pass_rate','version':'V2 Verified, 247 tasks','note':'Benchmark maintainer published common harness and exact task counts. Full agent build/budget audit is still required before final v1.0; candidate protocol only.'})
bench('ifbench','IFBench','work',6,'https://github.com/allenai/IFBench','Verifiable instruction following, exact test set and strict metric.','Original OOD evaluation','public',None)
bench('simpleqa-verified','SimpleQA Verified','factual',5,'https://huggingface.co/datasets/google/simpleqa-verified','Factual correctness and abstention; pin grading configuration.','1,000 questions','public',None)
bench('longbench2','LongBench V2','context',3,'https://github.com/THUDM/LongBench','Long-context reasoning; exact input length policy required.','V2','public',None)
bench('ruler','RULER','context',2,'https://github.com/NVIDIA/RULER','Synthetic context tasks at fixed lengths, not maximum advertised context length.','Fixed lengths pending pilot','public',None)
bench('global-mmlu','Global-MMLU','languages',3,'https://huggingface.co/datasets/CohereForAI/Global-MMLU','Balanced non-English language mix, identical tasks and scoring.','Language set pending pilot','review',None)
bench('mgsm','MGSM','languages',2,'https://huggingface.co/datasets/juletxara/mgsm','Multilingual arithmetic; use a fixed language mix.','Original test','public',None)
# Supplemental catalog: no candidate is eligible for the official composite.
extra=[
('terminal-40','Terminal-Bench 4.0','agents','https://github.com/harbor-framework/terminal-bench','Older terminal benchmark. Separate from 4.1.'),
('terminal-21','Terminal-Bench 2.1','agents','https://github.com/harbor-framework/terminal-bench','Older terminal benchmark. Separate from 4.x.'),
('terminal-science','Terminal-Bench Science','agents','https://hub.harborframework.com/','Terminal-based scientific research tasks.'),
('hle-diamond-full','HLE-Diamond · full','knowledge','https://www.lastexam.ai/blog/hle-diamond','1,000 questions; mixed modalities. Not interchangeable with text-only.'),
('hle','Humanity’s Last Exam','knowledge','https://lastexam.ai/','Original HLE, mixed modalities.'),
('matharena-est','MathArena · expected performance','reasoning','https://matharena.ai/','Published expected performance includes IRT estimates for missing results; displayed separately and never counted in OCI.'),
('swe-verified','SWE-bench Verified','coding','https://www.swebench.com/','500 human-validated tasks; agent/harness versions matter.'),
('swe-pro-hard51','SWE-bench Pro V2 · HARD-51','coding','https://labs.scale.com/leaderboard/swe_bench_pro_public_v2','Hard subset distinct from the full 642-task split.'),
('swe-lite','SWE-bench Lite','coding','https://www.swebench.com/','300-task subset.'),
('swe-multilingual','SWE-bench Multilingual','coding','https://www.swebench.com/','Multiple languages.'),
('swe-pro-legacy','SWE-bench Pro · unspecified release','coding','https://labs.scale.com/leaderboard/swe_bench_pro','Version must be identified; no core score.'),
('programbench','ProgramBench','coding','https://www.swebench.com/','Build programs from scratch. Verify released split.'),
('deep-swe','DeepSWE v1.1','coding','https://github.com/','Software engineering benchmark; source data to audit.'),
('humaneval','HumanEval / HumanEval+','coding','https://github.com/evalplus/evalplus','Code generation unit tests.'),
('mbpp','MBPP / MBPP+','coding','https://github.com/evalplus/evalplus','Python programming problems.'),
('bigcodebench','BigCodeBench','coding','https://bigcode-bench.github.io/','Complex code generation.'),
('aider-polyglot','Aider Polyglot','coding','https://aider.chat/docs/leaderboards/','Multi-language code editing.'),
('cruxeval','CRUXEval','coding','https://github.com/facebookresearch/cruxeval','Code execution reasoning.'),
('repobench','RepoBench','coding','https://github.com/Leolty/repobench','Repository-level context.'),
('aime-2026','AIME 2026','reasoning','https://matharena.ai/','Math competition; observed runs only.'),
('aime-2025','AIME 2025','reasoning','https://matharena.ai/','Math competition; contamination risk for later models.'),
('hmmt','HMMT','reasoning','https://matharena.ai/','Competition mathematics.'),
('usamo','USAMO','reasoning','https://matharena.ai/','Proof mathematics; judge audit.'),
('math500','MATH-500','reasoning','https://huggingface.co/datasets/HuggingFaceH4/MATH-500','Math problems; older and often saturated.'),
('gsm8k','GSM8K','reasoning','https://github.com/openai/grade-school-math','Grade-school mathematics.'),
('arc1-public','ARC-AGI-1 · Public','reasoning','https://github.com/fchollet/ARC-AGI','Public split only.'),
('arc3-public','ARC-AGI-3 · Public','reasoning','https://arcprize.org/arc-agi/3','Interactive novel environments; public games only. Official private scores excluded.'),
('bbh','BIG-Bench Hard','reasoning','https://github.com/suzgunmirac/BIG-Bench-Hard','Reasoning tasks.'),
('bbeh','BIG-Bench Extra Hard','reasoning','https://github.com/google-deepmind/bbeh','More challenging reasoning.'),
('musr','MuSR','reasoning','https://github.com/Zayne-sprague/MuSR','Multi-step reasoning.'),
('drop','DROP','reasoning','https://allenai.org/data/drop','Reading comprehension and reasoning.'),
('gaia','GAIA · public validation','agents','https://huggingface.co/datasets/gaia-benchmark/GAIA','Public validation only, not hidden test answers.'),
('agentbench','AgentBench','agents','https://github.com/THUDM/AgentBench','Agent tasks across environments.'),
('webarena','WebArena','agents','https://github.com/web-arena-x/webarena','Web tasks in controlled environments.'),
('workarena','WorkArena','agents','https://github.com/ServiceNow/WorkArena','Enterprise workflow automation.'),
('osworld','OSWorld','agents','https://os-world.github.io/','Desktop control. Version and online/offline split separate.'),
('osworld21-offline','OSWorld V2.1 · offline','agents','https://os-world.github.io/','Offline 82 tasks as reported by DeepSeek.'),
('appworld','AppWorld','agents','https://appworld.dev/','Realistic app and API tool use.'),
('browsergym','BrowserGym','agents','https://github.com/ServiceNow/BrowserGym','Browser agent environments.'),
('toolbench','ToolBench','agents','https://github.com/OpenBMB/ToolBench','Tool use.'),
('agentdojo','AgentDojo','agents','https://github.com/ethz-spylab/agentdojo','Agent security and robustness.'),
('toolsandbox','ToolSandbox','agents','https://github.com/apple/ToolSandbox','Stateful tool use.'),
('tau3','τ³-Bench · Banking','agents','https://taubench.com/','Banking domain; distinct from τ².'),
('tau2-retail','τ²-Bench · Retail','agents','https://github.com/sierra-research/tau2-bench','Retail domain only.'),
('tau2-telecom','τ²-Bench · Telecom','agents','https://github.com/sierra-research/tau2-bench','Telecom domain only.'),
('mmlu','MMLU','knowledge','https://github.com/hendrycks/test','Broad knowledge; legacy benchmark.'),
('mmlu-redux','MMLU-Redux','knowledge','https://huggingface.co/datasets/edinburgh-dawg/mmlu-redux','Cleaned older MMLU.'),
('scicode','SciCode','knowledge','https://scicode-bench.github.io/','Scientific coding.'),
('agieval','AGIEval','knowledge','https://github.com/ruixiangcui/AGIEval','Human examinations.'),
('gdpval-gold','GDPval Gold','work','https://evals.openai.com/','Public gold tasks; grader must be audited.'),
('financebench','FinanceBench','work','https://github.com/patronus-ai/financebench','Financial documents.'),
('legalbench','LegalBench','work','https://github.com/HazyResearch/legalbench','Legal reasoning.'),
('medqa','MedQA','knowledge','https://github.com/jind11/MedQA','Medical QA research benchmark.'),
('spider','Spider','coding','https://yale-lily.github.io/spider','Text-to-SQL.'),
('bird-sql','BIRD-SQL','coding','https://bird-bench.github.io/','SQL generation.'),
('ifeval','IFEval','work','https://github.com/google-research/google-research/tree/master/instruction_following_eval','Verifiable instruction following.'),
('m-ifeval','M-IFEval','languages','https://github.com/lightblue-tech/M-IFEval','Multilingual instruction adherence.'),
('multi-if','Multi-IF','languages','https://github.com/facebookresearch/Multi-IF','Multilingual multi-turn instruction following.'),
('wildbench','WildBench','work','https://github.com/allenai/WildBench','Real-user tasks; judge-dependent.'),
('alpacaeval','AlpacaEval','work','https://github.com/tatsu-lab/alpaca_eval','Preference-based, no composite conversion.'),
('truthfulqa','TruthfulQA','factual','https://github.com/sylinrl/TruthfulQA','Truthfulness.'),
('simpleqa','SimpleQA','factual','https://github.com/openai/simple-evals','Original factual question set.'),
('factscore','FActScore','factual','https://github.com/shmsw25/FActScore','Atomic factual claims.'),
('longbench1','LongBench V1','context','https://github.com/THUDM/LongBench','Original long-context benchmark.'),
('infinitebench','InfiniteBench','context','https://github.com/OpenBMB/InfiniteBench','Long context.'),
('nolima','NoLiMa','context','https://github.com/adobe-research/NoLiMa','Long context beyond literal matching.'),
('ceval','C-Eval','languages','https://cevalbenchmark.com/','Chinese language study.'),
('cmmlu','CMMLU','languages','https://github.com/haonan-li/CMMLU','Chinese knowledge.'),
('belebele','Belebele','languages','https://github.com/facebookresearch/belebele','Many-language reading comprehension.'),
('flores','FLORES','languages','https://github.com/facebookresearch/flores','Translation evaluation.'),
('hebrew','Hebrew LLM leaderboard','languages','https://huggingface.co/blog/leaderboard-hebrew','Hebrew-focused evaluation; per-test audit.'),
('mmmu','MMMU / MMMU-Pro','vision','https://mmmu-benchmark.github.io/','Multimodal expert reasoning.'),
('mathvista','MathVista','vision','https://mathvista.github.io/','Visual mathematics.'),
('ocrbench','OCRBench','vision','https://github.com/Yuliang-Liu/MultimodalOCR','OCR and documents.'),
('docvqa','DocVQA','vision','https://www.docvqa.org/','Document QA.'),
('chartqa','ChartQA','vision','https://github.com/vis-nlp/ChartQA','Chart understanding.'),
('videomme','Video-MME','vision','https://video-mme.github.io/','Video understanding.'),
('xstest','XSTest','safety','https://github.com/paul-rottger/xstest','Over-refusal assessment.'),
('harmbench','HarmBench','safety','https://github.com/centerforaisafety/HarmBench','Safety benchmark.'),
]
for id,name,cat,url,desc in extra:
    bench(id,name,cat,0,url,desc,openness='review')
# Source catalog; avoid any AA-derived values.
sources={
 'terminal':{'name':'Harbor Hub — Terminal-Bench 4.1','url':'https://hub.harborframework.com/orgs/terminal-bench/datasets/terminal-bench','type':'benchmark','note':'Official public leaderboard. Board label 4.1; per-run revision, harness versions and budgets may differ.'},
 'spreadsheet':{'name':'SpreadsheetBench 2 Verified: task outcomes','url':'https://spreadsheetbench.github.io/leaderboard/','type':'benchmark','note':'Exact passed / 247, mini-swe-agent, Excel, native maximum effort. Counts transcribed; percentages calculated without rounding before display.'},
 'hle':{'name':'CAIS & Scale — Introducing HLE-Diamond','url':'https://www.lastexam.ai/blog/hle-diamond','type':'benchmark','note':'Full mixed-modality 1,000 tasks, no tools, high reasoning, 128k output cap. Not text-only.'},
 'swe':{'name':'Scale Labs — SWE-Bench Pro V2, Full','url':'https://labs.scale.com/leaderboard/swe_bench_pro_public_v2?tab=full','type':'benchmark','note':'Full board. Mixed harnesses, effort and budgets. Scores are source-reported; no strict OCI admission.'},
 'math':{'name':'MathArena — expected performance','url':'https://matharena.ai/','type':'benchmark','note':'Published estimates use IRT imputation; not eligible for the index.'},
 'ds1214':{'name':'DeepSeek V4.1 Flash 1214 model card','url':'https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214','type':'vendor','note':'Self-reported; selected non-AA, public-benchmark candidates. OSWorld offline only.'},
 'ds41':{'name':'DeepSeek V4.1 Flash model card','url':'https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash','type':'vendor','note':'Instruct results reported by vendor; max reasoning. Base-model results not mixed.'},
 'kimi':{'name':'Moonshot — Kimi K3.1 Pro model card','url':'https://huggingface.co/moonshotai/Kimi-K3.1-Pro','type':'vendor','note':'Model card published numbers; only mapped public test candidates, no AA scores.'},
 'qwenq':{'name':'QDA Lab Qwen4 quantization comparison','url':'https://huggingface.co/qda-lab/QDA-Qwen4-35B-A3B-Q4-GGUF','type':'community','note':'Third-party reported BF16 baseline and quantized variants. Protocol insufficient for canonical admission.'},
 'qwen':{'name':'Qwen4-35B-A3B model card','url':'https://huggingface.co/Qwen/Qwen4-35B-A3B','type':'vendor','note':'Metadata only; 35B backbone + 20B ngram + 2B MTP.'},
 'liquid24':{'name':'Liquid AI — LFM2.5-24B-A2B evaluation','url':'https://huggingface.co/LiquidAI/LFM2.5-24B-A2B','type':'vendor','note':'Vendor comparison table; non-AA source-derived values only.'},
 'liquid350':{'name':'Liquid AI — LFM2.5-350M evaluation','url':'https://huggingface.co/LiquidAI/LFM2.5-350M','type':'vendor','note':'Vendor evaluation; benchmark configurations and variants differ.'},
 'nvidia':{'name':'NVIDIA Nemotron 3.5 Bolt 74B BF16','url':'https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-BF16','type':'vendor','note':'Vendor comparison. Quantized and BF16 results separate.'},
 'nanbeige':{'name':'Nanbeige4.3-33B evaluation submission','url':'https://huggingface.co/Nanbeige/Nanbeige4.3-33B/discussions/30','type':'vendor','note':'Reported model-card data. No independent evaluation implied.'},
 'minimax':{'name':'MiniMax M3.1 Flash model card','url':'https://huggingface.co/MiniMaxAI/MiniMax-M3.1-Flash','type':'vendor','note':'Vendor table; skip AA and unmapped benchmarks.'},
}
providers=[
 ('Anthropic','Claude','#da7757'),('Google','Gemini / Gemma','#4285f4'),('OpenAI','GPT / Codex','#0f9888'),('xAI','Grok','#8793a5'),('Meta','Llama / Muse','#4264e9'),('Mistral','Mistral / Magistral','#ed9230'),('Amazon','Nova / Ergo','#d98226'),('Microsoft','Phi / MAI','#298fd0'),('Cohere','Command','#9b70dc'),('IBM','Granite','#4778bd'),('Perplexity','Sonar','#1597af'),('AI21','Jamba','#7f79aa'),('DeepSeek','DeepSeek','#4b7bec'),('Moonshot AI','Kimi','#8669da'),('Alibaba','Qwen','#8054dc'),('Z.ai / Zhipu','GLM','#3c9a8c'),('MiniMax','MiniMax','#c851a8'),('Tencent','Hunyuan / Hy','#26a1bb'),('Baidu','ERNIE','#da6565'),('StepFun','Step','#6976e1'),('InclusionAI / Ant','Ling / Ring','#2b9a86'),('Xiaomi','MiMo','#fb8b41'),('Upstage','Solar','#f2b743'),('LG AI Research','EXAONE','#b34376'),('OpenBMB','MiniCPM','#457eae'),('Nanbeige','Nanbeige','#6898d7'),('NVIDIA','Nemotron','#65a441'),('Ai2','OLMo','#439e9d'),('TII','Falcon','#96a857'),('Liquid AI','LFM','#6e8be0'),('Dicta','DictaLM','#7299cb'),('Swiss AI','Apertus','#de6868'),('Thinking Machines Lab','Inkling','#781e9a'),('K2 / Horizon','K2 / Horizon','#8075ba'),('XSpark','XSpark','#e3a24e'),('Nex','Nex','#6079bc'),('VibeThinker','VibeThinker','#839962'),('G9V3','G9V3','#8b7eab'),('ByteDance','Seed / Doubao','#4786a6'),('Reflection AI','Beam','#737d8d'),('GitHub','Copilot','#82939e'),('Subquadratic','SubQ','#917ac9'),('Sakana AI','Sakana','#879f9a'),('Nous Research','Hermes','#977bb3'),('Essential AI','Essential','#aa8b72'),('01.AI','Yi','#808fad'),('InternLM','InternLM','#8c9b7f'),('Baichuan','Baichuan','#bc9478')]
P={p[0]:dict(name=p[0],family=p[1],color=p[2]) for p in providers}
models={}
def slug(s): return re.sub('[^a-z0-9]+','-',s.lower()).strip('-')
def model(name,provider,source=None,access='unknown',**meta):
    id=slug(name)
    if id not in models:
        models[id]=dict(id=id,name=name,provider=provider,access=access,source=source,status='catalogued' if source else 'watchlist',**meta)
    else:
        models[id].update({k:v for k,v in meta.items() if v is not None})
        if source: models[id].update(source=source,status='catalogued')
        if access!='unknown': models[id]['access']=access
    return id
# Real source-identified records. For unpublished metadata, use null / unknown.
def closed(name,p,src=None,**kw): return model(name,p,src,'proprietary',**kw)
def openw(name,p,src=None,**kw): return model(name,p,src,'open_weights',**kw)
for n in ['Claude Fable 5.2','Claude Fable 5.1','Claude Opus 5.5','Claude Sonnet 5.5','Claude Sonnet 5','Claude Opus 5','Claude Haiku 5.5','Claude Opus 4.6','Claude Haiku 4.5']:
    closed(n,'Anthropic',sources['hle']['url'] if n in ['Claude Fable 5.2','Claude Opus 5.5','Claude Sonnet 5.5'] else sources['spreadsheet']['url'])
for n in ['GPT-6.3 Astra','GPT-6.2 Astra','GPT-6.2 Sol','GPT-6.1 Sol','GPT-6.1 Terra','GPT-6 Astra','GPT-6 Luna','GPT-5.6 Sol','GPT-5.6 Terra','GPT-5.6 Luna','GPT-5.4 Mini']:
    closed(n,'OpenAI',sources['spreadsheet']['url'])
for n in ['Gemini 4 Neon','Gemini 4 Carbon','Gemini 4 Hydrogen','Gemini 4 Argon','Gemini Helium','Gemini 3.8 Flash','Gemini 3.1 Pro']:
    closed(n,'Google',sources['terminal']['url'])
for n in ['Grok 4.7']: closed(n,'xAI',sources['hle']['url'])
for n in ['Muse Wonder','Muse Wonder 1.0','Muse Spark 1.3','Muse Spark Open']: model(n,'Meta',sources['spreadsheet']['url'] if n=='Muse Wonder' else sources['swe']['url'])
closed('Amazon Ergo 1.0','Amazon',sources['spreadsheet']['url'])
closed('Mistral Large 4.0','Mistral',sources['spreadsheet']['url'])
openw('DeepSeek V4.1 Flash 1214','DeepSeek',sources['ds1214']['url'],license='MIT',architecture='MoE')
openw('DeepSeek V4.1 Flash 1017','DeepSeek','https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017',architecture='MoE')
openw('DeepSeek V4.1 Flash','DeepSeek',sources['ds41']['url'],architecture='MoE',backboneB=552,activeBRange='8 / 16',context=1048576)
model('DeepSeek V4 Pro 0813','DeepSeek',sources['terminal']['url'])
openw('Kimi K3.1 Pro','Moonshot AI',sources['kimi']['url'],totalB=2800,activeB=104,architecture='MoE',context=1048576,license='Kimi K3.1 Pro')
model('Kimi K3','Moonshot AI',sources['swe']['url'])
for n in ['MiniMax M4','MiniMax M3.1 Flash','MiniMax M2.5']: model(n,'MiniMax',sources['minimax']['url'] if n=='MiniMax M3.1 Flash' else sources['spreadsheet']['url'])
openw('MiniMax M3.1 Flash','MiniMax',sources['minimax']['url'],totalB=428,activeB=23,context=1000000,architecture='MoE')
for n in ['GLM 5.3','GLM 5.3 Flash','GLM 5.4']: model(n,'Z.ai / Zhipu',sources['spreadsheet']['url'] if n!='GLM 5.4' else None)
for n in ['HY4','HY4 Flash']: model(n,'Tencent',sources['spreadsheet']['url'])
model('MiMo V2.6 Flash','Xiaomi',sources['spreadsheet']['url'])
openw('MiMo V2.6 Flash RL','Xiaomi','https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL')
for n in ['Inkling 2 Small','Inkling 2 Mini','Inkling Small','Inkling']: model(n,'Thinking Machines Lab',sources['spreadsheet']['url'])
model('Beam 1.0','Reflection AI',sources['terminal']['url'])
model('SubQ Savant 1.4','Subquadratic',sources['spreadsheet']['url'])
model('Copilot Fusion','GitHub',sources['terminal']['url'],system=True)
openw('Qwen4-35B-A3B','Alibaba',sources['qwen']['url'],totalB=57,backboneB=35,activeB=3,architecture='MoE',context=1048576,license='Apache-2.0',note='57B includes 20B n-gram embedding and 2B MTP; backbone 35B as officially reported.')
openw('Qwen3.6-35B-A3B','Alibaba',sources['liquid24']['url'],backboneB=35,activeB=3,architecture='MoE')
openw('Qwen3.5-0.8B Instruct','Alibaba',sources['liquid350']['url'],totalB=.8)
openw('Qwen3.5-0.8B Thinking','Alibaba',sources['liquid350']['url'],totalB=.8)
openw('Gemma 4 26B-A4B IT','Google',sources['nvidia']['url'],backboneB=26,activeB=4,architecture='MoE')
openw('Gemma 3 1B IT','Google',sources['liquid350']['url'],totalB=1)
openw('Nemotron 3.5 Bolt 74B-A9B BF16','NVIDIA',sources['nvidia']['url'],backboneB=74,activeB=9,architecture='MoE',license='OpenMDW v1.1')
openw('Nemotron 3.5 Bolt 74B-A9B IQ2','NVIDIA',sources['nvidia']['url'],backboneB=74,activeB=9,architecture='MoE',precision='IQ2',license='OpenMDW v1.1')
openw('Nemotron 3.5 Lightning 30B-A3B','NVIDIA',sources['nvidia']['url'],backboneB=30,activeB=3,architecture='MoE')
model('Nemotron 3.5 Super VL','NVIDIA',sources['terminal']['url'])
openw('LFM2.5-24B-A2B','Liquid AI',sources['liquid24']['url'],backboneB=24,activeB=2,architecture='MoE')
openw('LFM2.5-350M','Liquid AI',sources['liquid350']['url'],totalB=.35)
openw('LFM2-350M','Liquid AI',sources['liquid350']['url'],totalB=.35)
openw('LFM3-1.7B','Liquid AI','https://huggingface.co/LiquidAI/LFM3-1.7B',totalB=1.7)
openw('Granite 4.0-H-350M','IBM',sources['liquid350']['url'],totalB=.35)
openw('Granite 4.0-350M','IBM',sources['liquid350']['url'],totalB=.35)
for b in [3,8]: openw(f'Granite 4.1 {b}B LLMON Preview','IBM',f'https://huggingface.co/ibm-granite/granite-4.1-{b}b-llmon-preview',totalB=b,license='Apache-2.0',release='2026-11-12')
openw('Ling 3.2 Air','InclusionAI / Ant','https://huggingface.co/inclusionAI/Ling-3.2-air',totalB=124,activeB=5.5,architecture='MoE',license='MIT')
model('Step 5 Preview','StepFun','https://huggingface.co/stepfun-ai/Step-5-Preview')
openw('Nanbeige4.3-33B','Nanbeige','https://huggingface.co/Nanbeige/Nanbeige4.3-33B',backboneB=33)
# Explicit watchlist records are NOT asserted released or verified. No scores.
for p,names in {
 'Microsoft':['Phi / MAI — latest model to verify'],
 'Cohere':['Command — latest model to verify'],
 'Perplexity':['Sonar — latest model to verify'],
 'AI21':['Jamba — latest model to verify'],
 'Baidu':['ERNIE — latest model to verify'],
 'Upstage':['Solar — latest model to verify'],
 'LG AI Research':['EXAONE — latest model to verify'],
 'OpenBMB':['MiniCPM5-15B-A2.5B','MiniCPM5-2B'],
 'Ai2':['OLMo — latest model to verify'],
 'TII':['Falcon — latest model to verify'],
 'Dicta':['DictaLM — latest model to verify'],
 'Swiss AI':['Apertus — latest model to verify'],
 'K2 / Horizon':['K2 / Horizon — exact release to verify'],
 'XSpark':['Spark-X2.6 4B','Spark-X2.6 1.7B'],
 'Nex':['Nex — exact release to verify'],
 'VibeThinker':['VibeThinker — exact release to verify'],
 'G9V3':['G9V3 — exact release to verify'],
 'ByteDance':['Seed / Doubao — latest model to verify'],
 'Sakana AI':['Sakana — latest model to verify'],
 'Nous Research':['Hermes — latest model to verify'],
 'Essential AI':['Essential — latest model to verify'],
 '01.AI':['Yi — latest model to verify'],
 'InternLM':['InternLM — latest model to verify'],
 'Baichuan':['Baichuan — latest model to verify'],
 'Alibaba':['Qwen4 Max'],
 'Meta':['Llama — latest model to verify','Muse Ember 1.1'],
 'Amazon':['Nova — latest model to verify'],
 'InclusionAI / Ant':['Ling 3.1 Flash','Ling 3.0 Tiny','Ring — latest model to verify'],
 'Google':['Gemma 4 E2B','Gemma 4 E4B','Gemini 4 Titanium'],
 'NVIDIA':['Nemotron-Labs Cascade-3','Nemotron 3.5 Decision 8B'],
 'Nanbeige':['Nanbeige4.3-3B']
}.items():
    for n in names: model(n,p)
# Additional source-identified models, with missing performance fields left blank.
openw('MiniCPM5-15B-A2.5B','OpenBMB','https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B',totalB=15,activeB=2.5,architecture='MoE',license='Apache-2.0',gguf='https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-GGUF')
openw('Solar Open2 250B','Upstage','https://huggingface.co/upstage/Solar-Open2-250B',totalB=250,activeB=15,architecture='MoE',context=1048576)
openw('Solar Open 100B','Upstage','https://huggingface.co/upstage/Solar-Open-100B',totalB=102.6,activeB=12,architecture='MoE',context=131072)
for b in [8,70]: openw(f'Apertus v1.5 {b}B','Swiss AI','https://huggingface.co/swiss-ai/Apertus-v1.5-8B-base',totalB=b,context=262144,license='Apache-2.0',note='Post-trained family variant; source card documents family.')
openw('DictaLM-3.0-1.7B-Instruct','Dicta','https://huggingface.co/dicta-il/DictaLM-3.0-1.7B-Instruct',totalB=1.7,license='Apache-2.0')
openw('DictaLM-3.0-Nemotron-12B-Instruct-FP8','Dicta','https://huggingface.co/dicta-il/DictaLM-3.0-Nemotron-12B-Instruct-FP8',totalB=12,precision='FP8',license='NVIDIA Open Model License')
for n,b,a in [('K-EXAONE-2.0-750B-A37B',750,37),('K-EXAONE-236B-A23B',236,23),('EXAONE-4.5-33B',33,None)]: openw(n,'LG AI Research','https://huggingface.co/LGAI-EXAONE/models',totalB=b,activeB=a)
for n,a in [('MAI Code 2',80),('MAI Code 2 Flash',12)]: model(n,'Microsoft','https://microsoft.ai/pdf/MAI-Code-2-And-MAI-Code-2-Flash-Model-Card.pdf',activeB=a,architecture='MoE',context=1048576,release='2026-11-17')
openw('Command A+','Cohere','https://cohere.com/blog/command-a-plus',totalB=218,activeB=25,architecture='MoE',context=131072,license='Apache-2.0')
for n,b,a in [('Jamba Mini 2',52,12),('Jamba Large 1.7',398,94),('Jamba 3B',3,None)]: model(n,'AI21','https://docs.ai21.com/docs/jamba-foundation-models',totalB=b,activeB=a,context=262144)
for n in ['Sonar Pro','Sonar Reasoning Pro','Sonar Deep Research']: model(n,'Perplexity','https://www.perplexity.ai/en-GB/hub/blog/agent-api-one-place-to-build-with-llms-the-web-and-agents',system=True,note='Search/agent system; see migration and availability in source.')
results=[]
def add(name,b,score,s,protocol,version=None,effort='unknown',harness='unknown',metric='accuracy',n=None,passed=None,ci=None,cost=None,time=None,eligible=False,notes='', track='reported'):
    mid=slug(name)
    if mid not in models: raise ValueError(name)
    source=sources[s]
    r=dict(id=f'{mid}--{b}--{s}--{slug(protocol)}',model=mid,benchmark=b,score=round(score,8),source=s,source_url=source['url'],observed_at=DATE,version=version or next(x['version'] for x in benchmarks if x['id']==b),protocol=protocol,effort=effort,harness=harness,metric=metric,track=track,verification=source['type'],eligible=eligible,notes=notes)
    for k,v in [('n',n),('passed',passed),('reported_ci',ci),('reported_cost_usd',cost),('reported_time',time)]:
        if v is not None:r[k]=v
    if any(x['id']==r['id'] for x in results): raise ValueError('duplicate '+r['id'])
    results.append(r)
spread=[('Claude Fable 5.2',173),('Claude Sonnet 5.5',160),('Claude Opus 5.5',157),('Claude Fable 5.1',148),('Gemini 4 Hydrogen',132),('Gemini 4 Neon',124),('HY4',124),('Kimi K3.1 Pro',122),('MiniMax M4',122),('Claude Haiku 5.5',119),('Inkling 2 Small',111),('GPT-6.2 Astra',109),('DeepSeek V4.1 Flash 1017',108),('MiMo V2.6 Flash',106),('Claude Sonnet 5',105),('DeepSeek V4.1 Flash 1214',105),('GLM 5.3 Flash',101),('Muse Wonder',100),('GPT-6.1 Sol',99),('Claude Opus 4.6',98),('GPT-6.2 Sol',98),('Inkling 2 Mini',97),('SubQ Savant 1.4',96),('HY4 Flash',92),('GPT-6 Luna',91),('Mistral Large 4.0',85),('Qwen4-35B-A3B',82),('Grok 4.7',81),('Amazon Ergo 1.0',80),('Beam 1.0',76)]
for name,n in spread: add(name,'spreadsheet-v2',100*n/247,'spreadsheet','spreadsheet-v2-excel-mini-swe-max',effort='model-native max',harness='mini-swe-agent',metric='pass_rate',n=247,passed=n,eligible=True,track='maximum',notes='Common task outcome table; exact agent build and run budgets pending audit; candidate protocol.')
term=[
('Copilot Fusion','GitHub Copilot','max',71.2,2.9,2000),
('GPT-6.3 Astra','Codex','max',68.2,2.1,1700),
('Claude Opus 5.5','Claude Code','max',65.8,3.1,4700),
('Claude Fable 5.2','Claude Code','max',65.8,2.8,16500),
('Gemini 4 Carbon','Antigravity CLI','high',64.5,3.2,1400),
('Gemini 4 Neon','Antigravity CLI','xhigh',61.2,2.8,1900),
('GPT-6.1 Sol','Codex','max',60.9,3.0,634.24),
('Gemini Helium','Antigravity CLI','xhigh',60.6,3.4,742.02),
('GPT-6 Astra','Codex','max',60.3,2.8,3300),
('Kimi K3.1 Pro','Claude Code','max',59.7,4.2,1100),
('Claude Fable 5.1','Claude Code','xhigh',57.6,3.3,4900),
('DeepSeek V4.1 Flash 1214','Claude Code','max',57.0,3.6,68.69),
('Gemini 4 Hydrogen','Antigravity CLI','high',56.4,3.0,784.24),
('Gemini 4 Argon','Antigravity CLI','high',55.5,2.8,1100),
('Claude Opus 5','Claude Code','xhigh',53.3,3.1,6100),
('GPT-6.1 Terra','Codex','max',53.3,3.1,874.44),
('GPT-5.6 Luna','Codex','max',17.6,2.9,346.67),
('DeepSeek V4 Pro 0813','Claude Code','max',6.7,2.5,727.02),
('Beam 1.0','mini-swe-agent','none',6.4,1.7,220.96),
('Gemini 3.1 Pro','Antigravity CLI','high',2.7,1.7,3700),
('GPT-5.4 Mini','Codex','xhigh',1.8,1.3,671.57),
('Inkling Small','mini-swe-agent','none',.9,.9,49.55),
('Nemotron 3.5 Super VL','mini-swe-agent','none',.3,.6,None),
('Inkling','mini-swe-agent','none',0,0,1000)]
for name,h,e,v,ci,cost in term: add(name,'terminal-41',v,'terminal','harbor-board-'+h+'-'+e,effort=e,harness=h,ci=ci,cost=cost,metric='mean_task_accuracy',notes='Board-level system run; costs are total reported USD (rounded where source uses k). Exact revision/agent version unverified.')
for name,v in zip(['Claude Fable 5.2','GPT-6.3 Astra','Gemini 4 Neon','Gemini 4 Carbon','GPT-6.2 Sol','Claude Opus 5.5','Muse Wonder','Claude Sonnet 5.5','Kimi K3.1 Pro','Inkling 2 Small','Grok 4.7'],[74.3,66.3,65.2,63.6,58.3,54.6,34.7,33.1,29.5,24,22.8]):
    add(name,'hle-diamond-full',v,'hle','hle-diamond-full-no-tools-high-128k',version='HLE-Diamond full',effort='high',harness='CAIS evaluation, no tools',n=1000,notes='Full dataset (includes image questions), 128k output cap.')
swe=[('Claude Opus 5','Claude Code','xhigh',99.40,.40),('Gemini 4 Argon','mini-swe-agent','high',99.22,.45),('Claude Fable 5.1','Claude Code','high',99.10,.50),('Inkling 2 Small','mini-swe-agent','xhigh',97.66,1.46),('GPT-6 Astra','Codex','high',96.90,1.10),('Muse Wonder 1.0','mini-swe-agent','xhigh',96.73,1.12),('MiniMax M3.1 Flash','mini-swe-agent','xhigh',96.57,1.16),('GPT-6.1 Sol','mini-swe-agent','xhigh',96.11,1.24),('Claude Sonnet 5.5','mini-swe-agent','xhigh',95.79,1.30),('GLM 5.3','mini-swe-agent','max',95.60,1.30),('GPT-5.6 Sol','Codex','xhigh',95.50,1.40),('Muse Spark Open','mini-swe-agent','xhigh',95.02,1.43),('Gemini 3.8 Flash','mini-swe-agent','high',94.86,1.46),('Claude Sonnet 5','Claude Code','xhigh',93.15,1.71),('GPT-5.6 Terra','Codex','xhigh',92.37,1.81),('Inkling','mini-swe-agent','xhigh',89.88,2.10),('Claude Haiku 5.5','mini-swe-agent','high',87.23,2.36)]
for name,h,e,v,ci in swe: add(name,'swe-pro-v2',v,'swe','scale-full-'+h+'-'+e,effort=e,harness=h,ci=ci,metric='published_board_score',notes='Displayed exactly as published on Full tab; verify run budgets, absolute metric and full task IDs before admission.')
for name,v,ci,cost,e in [('GPT-6.3 Astra',97.7,2.6,9.29,'max'),('GPT-6.2 Astra',86.4,2.4,5.44,'max'),('Gemini 4 Neon',84.8,5.4,14.19,'high'),('Kimi K3.1 Pro',47.5,4,2.76,'max')]:
    add(name,'matharena-est',v,'math','matharena-expected-performance',version='December 20 snapshot',effort=e,ci=ci,cost=cost,metric='estimated_expected_performance',notes='Includes estimated missing scores; not a directly measured result.')
# Vendor score records explicitly never eligible. Keep only observed scores and label protocol.
def vendor(name,s,vals,e='reported',h='not fully specified'):
    for b,v in vals.items(): add(name,b,v,s,'vendor-'+s,effort=e,harness=h,metric='source_reported_percent')
vendor('DeepSeek V4.1 Flash 1214','ds1214',{'terminal-41':61.1,'terminal-science':46.5,'osworld21-offline':83.3},'vendor-reported','Claude Code (coding)')
vendor('DeepSeek V4.1 Flash 1017','ds1214',{'terminal-41':39.2,'terminal-science':11.3,'osworld21-offline':74.9})
vendor('DeepSeek V4.1 Flash','ds41',{'gpqa':90.9,'hle':36.8},'max')
vendor('Kimi K3.1 Pro','kimi',{'terminal-40':65.7,'terminal-science':38.1,'programbench':31.5,'deep-swe':75.5,'browsecomp':92.1,'gpqa':94.2},'max')
vendor('Qwen4-35B-A3B','qwenq',{'gpqa':88,'mmlu-pro':84.9,'ifbench':51.7,'ifeval':82.6,'livecode-v6':75.2,'aime-2025':96.9},'BF16 baseline')
vendor('MiniMax M3.1 Flash','minimax',{'terminal-40':38.1,'deep-swe':73.7,'hle':43.4})
vendor('Nanbeige4.3-33B','nanbeige',{'terminal-21':80.9,'terminal-40':23.8,'deep-swe':65.5,'swe-pro-legacy':60.3,'gpqa':89.5,'aime-2026':95.2})
for name,vals in [
 ('LFM2.5-24B-A2B',[65.01,80.71,8.04,26.75,74.42,7.40,96.75,74.69,84.38,96.04,51.0]),
 ('Qwen3.6-35B-A3B',[65.00,75.02,7.63,37.62,83.69,7.69,93.06,64.21,81.53,96.73,66.2]),
 ('Gemma 4 26B-A4B IT',[57.09,72.09,4.54,25.62,74.90,8.57,92,47.44,82.19,95.66,25.8]),
 ('Nemotron 3.5 Lightning 30B-A3B',[53.78,75.13,7.01,28.69,72.42,5.65,94.19,71.67,82.34,96.40,53.4])]:
    vendor(name,'liquid24',dict(zip(['bfcl-v4','toolsandbox','tau3','webarena','gpqa','hle','ifeval','ifbench','multi-if','math500','swe-verified'],vals)))
for name,vals in [
 ('LFM2.5-350M',[30.64,20.01,76.96,40.69,44.92,21.86,18.86,17.84]),
 ('LFM2-350M',[27.58,19.29,64.96,18.20,32.92,12.29,10.82,5.56]),
 ('Granite 4.0-H-350M',[22.32,13.14,61.27,17.22,28.70,13.28,13.74,6.14]),
 ('Granite 4.0-350M',[25.91,12.84,53.48,15.98,24.21,13.73,2.92,6.14]),
 ('Qwen3.5-0.8B Instruct',[27.41,37.42,59.94,22.87,41.68,18.70,12.57,6.14]),
 ('Qwen3.5-0.8B Thinking',[19.29,None,32.93,22.00,26.44,25.39,14.33,7.02]),
 ('Gemma 3 1B IT',[23.89,14.04,63.49,12.91,20.33,7.17,9.36,6.43])]:
    vendor(name,'liquid350',{b:v for b,v in zip(['gpqa','mmlu-pro','ifeval','ifbench','multi-if','bfcl-v4','tau2-telecom','tau2-retail'],vals) if v is not None})
for name,vals in [
 ('Qwen3.6-35B-A3B',[44.38,10.52,19.56,35.33,83.40,48.74,36.60]),
 ('Gemma 4 26B-A4B IT',[37.22,14.02,17.42,40.28,79.61,26.30,38.20]),
 ('Nemotron 3.5 Lightning 30B-A3B',[23.46,9.48,10.47,31.38,75.57,36.81,None]),
 ('Nemotron 3.5 Bolt 74B-A9B IQ2',[50.98,17.01,25.30,41.02,86.43,66.75,50.86]),
 ('Nemotron 3.5 Bolt 74B-A9B BF16',[53.93,17.01,28.73,44.49,88.83,70,50.25])]:
    vendor(name,'nvidia',{b:v for b,v in zip(['terminal-21','tau3','hle','scicode','gpqa','browsecomp','webarena'],vals) if v is not None})
def write(name,obj): (D/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
D.mkdir(exist_ok=True)
write('methodology.json',dict(version='1.0-rc1',status='pilot',date=DATE,provisional_min_coverage=75,minimum_category_coverage=50,categories=[dict(id=i,en=en,he=he,weight=w) for i,en,he,w in categories],notes='Proposed fixed weights. No official production rank until pilot and canonical protocol audit are complete.'))
write('benchmarks.json',benchmarks)
write('providers.json',list(P.values()))
write('models.json',list(models.values()))
write('sources.json',sources)
write('results.json',results)
print(len(models),'model records',len(P),'providers',len(benchmarks),'benchmarks',len(results),'runs')
