import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {validateData,scoreModel,scoreProfile,csv} from '../src/engine.mjs';
const root=new URL('../',import.meta.url),read=n=>JSON.parse(readFileSync(new URL('data/'+n+'.json',root),'utf8'));
const keys=['models','providers','benchmarks','results','sources','methodology'];
const data=Object.fromEntries(keys.map(k=>[k,read(k)]));
validateData(data);
const scores=data.models.map(m=>({...scoreModel(data,m.id),profiles:data.methodology.headline_panel?Object.fromEntries(['headline',...Object.keys(data.methodology.profiles||{})].map(p=>[p,scoreProfile(data,m.id,p)])):undefined}));
console.log(JSON.stringify({methodology:data.methodology.version,models:data.models.length,providers:data.providers.length,benchmarks:data.benchmarks.length,results:data.results.length,modelsWithEvidence:new Set(data.results.map(r=>r.model)).size,canonicalRecords:data.results.filter(r=>r.eligible).length,officialRanked:scores.filter(s=>s.official).length,headlineRanked:scores.filter(s=>s.profiles?.headline?.rankable).length,watchlist:data.models.filter(m=>m.status==='watchlist').length},null,2));
if(process.argv.includes('--export')){
  mkdirSync(new URL('data/exports/',root),{recursive:true});
  for(const n of ['models','providers','benchmarks','results'])writeFileSync(new URL('data/exports/'+n+'.csv',root),csv(data[n]));
  writeFileSync(new URL('data/exports/oci-scores.json',root),JSON.stringify(scores,null,2)+'\n');
}
if(process.argv.includes('--snapshot')){
  const date=process.argv[process.argv.indexOf('--snapshot')+1];
  if(!/^\d{4}-\d\d-\d\d$/.test(date??''))throw Error('Supply date YYYY-MM-DD');
  writeFileSync(new URL('data/snapshots/'+date+'.json',root),JSON.stringify({date,...data},null,2)+'\n',{flag:'wx'});
}
