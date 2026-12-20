export function assert(condition,message){if(!condition)throw new Error(message)}
export function round(n,p=1){return Number(n.toFixed(p))}
export function getWeights(benchmarks,categoryWeights){
  // Absolute fixed benchmark weights unless explicitly customized.
  const totals={}; for(const b of benchmarks) if(b.weight>0)totals[b.category]=(totals[b.category]||0)+b.weight;
  if(!categoryWeights)return Object.fromEntries(benchmarks.filter(b=>b.weight>0).map(b=>[b.id,b.weight]));
  let sum=Object.values(categoryWeights).reduce((a,b)=>a+(Number.isFinite(+b)&&+b>=0?+b:0),0)
  if(sum===0)return {};
  return Object.fromEntries(benchmarks.filter(b=>b.weight>0).map(b=>[b.id,(Math.max(0,+categoryWeights[b.category]||0)/sum*100)*(b.weight/totals[b.category])]))
}
export function admissible(r,b,track='maximum'){
  return !!(b && b.weight>0 && b.canonical && r.eligible===true &&
    ['benchmark','independent'].includes(r.verification) && r.track===track &&
    r.protocol===b.canonical.protocol && r.version===b.canonical.version &&
    r.metric===b.canonical.metric && Number.isFinite(r.score) && r.score>=0&&r.score<=100);
}
export function canonicalResults(data,modelId,track='maximum'){
  const out=new Map();
  const byId=new Map(data.benchmarks.map(b=>[b.id,b]));
  for(const r of data.results.filter(r=>r.model===modelId)){
    if(!admissible(r,byId.get(r.benchmark),track))continue;
    // Do not choose the highest score. A duplicate canonical run fails validation.
    if(out.has(r.benchmark))throw new Error('Multiple canonical runs for '+modelId+' '+r.benchmark);
    out.set(r.benchmark,r);
  }
  return out;
}
export function scoreModel(data,modelId,{track='maximum',categoryWeights=null,restrict=null}={}){
  const weights=getWeights(data.benchmarks,categoryWeights);
  const rs=canonicalResults(data,modelId,track);
  let covered=0,weighted=0,total=0,count=0;
  const cats={};
  for(const b of data.benchmarks){
    if(restrict&&!restrict.has(b.id))continue;
    const w=weights[b.id]||0;if(!w)continue;
    total+=w;
    cats[b.category]??={covered:0,weight:0,weighted:0};
    const c=cats[b.category];c.weight+=w;
    if(rs.has(b.id)){
      const r=rs.get(b.id);count++;covered+=w;weighted+=w*r.score/100;c.covered+=w;c.weighted+=w*r.score/100;
    }
  }
  const coverage=total?covered/total*100:0;
  const observed=covered?weighted/covered*100:null;
  const lower=total?weighted/total*100:0;
  const upper=total?(weighted+total-covered)/total*100:100;
  const category=Object.fromEntries(Object.entries(cats).map(([k,v])=>[k,{coverage:100*v.covered/v.weight,score:v.covered?100*v.weighted/v.covered:null}]));
  const full=total>0&&Math.abs(covered-total)<1e-7;
  const qualifies=coverage>=data.methodology.provisional_min_coverage-1e-8&&Object.values(category).every(c=>c.coverage>=data.methodology.minimum_category_coverage-1e-8);
  const official=full&&data.methodology.status==='final'&&!restrict&&!categoryWeights;
  return {model: modelId,observed,coverage,lower,upper,count,totalWeight:total,weightedCoverage:covered,category,full,official,status:official?'official':full?'complete-pilot':qualifies?'provisional':covered?'partial':'missing'};
}
export function commonBenchmarks(data,modelIds,track='maximum'){
  if(!modelIds.length)return new Set();
  let common=new Set(canonicalResults(data,modelIds[0],track).keys());
  for(const id of modelIds.slice(1)){const rs=canonicalResults(data,id,track);common=new Set([...common].filter(k=>rs.has(k)))}
  return common;
}
export function validateData(data){
  const unique=(xs,key)=>{const ids=new Set();for(const x of xs){assert(x[key],key+' missing');assert(!ids.has(x[key]),'Duplicate '+key+': '+x[key]);ids.add(x[key])}return ids};
  const models=unique(data.models,'id'),bench=unique(data.benchmarks,'id'),providers=unique(data.providers,'name');
  unique(data.results,'id');
  assert(Math.abs(data.benchmarks.reduce((a,b)=>a+b.weight,0)-100)<1e-7,'Weights must sum to 100');
  for(const c of data.methodology.categories){assert(data.benchmarks.filter(b=>b.category===c.id).reduce((n,b)=>n+b.weight,0)===c.weight,'Category weight mismatch: '+c.id)}
  const canonical=new Set();
  for(const m of data.models){assert(providers.has(m.provider),'Unknown provider '+m.provider);assert(['open_weights','proprietary','unknown'].includes(m.access),'Invalid access');}
  for(const b of data.benchmarks){assert(Number.isFinite(b.weight)&&b.weight>=0,'Invalid weight: '+b.id);assert(/^https:\/\//.test(b.url),'Missing benchmark URL')}
  for(const r of data.results){
    assert(models.has(r.model),'Unknown model: '+r.model);assert(bench.has(r.benchmark),'Unknown benchmark: '+r.benchmark);
    assert(Number.isFinite(r.score)&&r.score>=0&&r.score<=100,'Invalid score: '+r.id);
    assert(data.sources[r.source]&&data.sources[r.source].url===r.source_url,'Invalid provenance: '+r.id);
    assert(!/artificialanalysis\.ai/i.test(r.source_url),'AA scores forbidden');
    if(r.passed!=null){assert(Number.isInteger(r.n)&&r.n>0&&r.passed>=0&&r.passed<=r.n,'Invalid count');assert(Math.abs(r.score-r.passed/r.n*100)<1e-6,'Score/count mismatch')}
    if(r.eligible){const b=data.benchmarks.find(b=>b.id===r.benchmark);assert(admissible(r,b,r.track),'Ineligible canonical result: '+r.id);const key=[r.model,r.benchmark,r.track].join('|');assert(!canonical.has(key),'Duplicate canonical: '+key);canonical.add(key)}
  }
  return true;
}
export function csv(rows){
  if(!rows.length)return '';
  const fields=[...new Set(rows.flatMap(r=>Object.keys(r)))];
  const str=x=>{const s=x==null?'':typeof x==='object'?JSON.stringify(x):String(x);return '"'+s.replaceAll('"','""')+'"'};
  return [fields.map(str).join(','),...rows.map(r=>fields.map(f=>str(r[f])).join(','))].join('\n');
}

// Research profiles have fixed columns and weights; incomplete rows must never acquire a rank.
export function scoreProfile(data,modelId,profile='headline'){
  const ids=profile==='headline'?data.methodology.headline_panel:data.methodology.profiles?.[profile];
  if(!ids?.length)throw Error('Unknown research profile: '+profile);
  const s=scoreModel(data,modelId,{restrict:new Set(ids)});
  return {...s,profile,score:s.full?s.observed:null,rankable:s.full,missing:ids.filter(id=>!canonicalResults(data,modelId).has(id))};
}
