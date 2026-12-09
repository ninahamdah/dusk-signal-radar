// Dusk Signal Radar model: peer-fitted value x fitted token odds.
// Board rule is the house rule read broadly (758 = 198 ranked + 416 live-token + 144 set aside).
export type Protocol = { slug:string; name:string; category:string|null; chains:string[]; tvl_usd:number; change_7d:number|null; mcap_usd:number|null; listed_at:string|null; gecko_id:string|null; symbol:string|null };
export type Snapshot = { as_of:string; source:string; floor_usd:number; protocols:Protocol[]; watchlist:string[] };
export function parseSnapshot(text:string):Snapshot { return JSON.parse(text) as Snapshot; }
const EXCLUDED = new Set(['Bridge','Canonical Bridge','Liquid Staking','Liquid Restaking','Restaked BTC','CEX']);
const EXCHANGES = new Set(['Binance','Coinbase','Bybit','Kraken','Bitget','OKX','Bitfinex','Gemini']);
export function isLive(p:Protocol){ return !!(p.symbol || p.gecko_id); }
export function isRankable(p:Protocol){
  if (isLive(p)) return false;
  if (p.category && EXCLUDED.has(p.category)) return false;
  if (/\b(wrapped|staked|staking)\b/i.test(p.name)) return false;
  if (/\s([vV]\d+|\d+\.\d+)$/.test(p.name)) return false;
  if (EXCHANGES.has(p.name.split(/\s+/)[0]!)) return false;
  return true;
}
const AS_OF = Date.parse('2026-11-14T00:00:00Z');
const ageYears = (p:Protocol)=> p.listed_at ? Math.max(0,(AS_OF-Date.parse(p.listed_at))/31557600000) : 1.5;
const clamp=(x:number,a:number,b:number)=>Math.min(b,Math.max(a,x));
const median=(xs:number[])=>{const s=[...xs].sort((a,b)=>a-b);return s.length?s[Math.floor(s.length/2)]!:0;};
const mean=(xs:number[])=>xs.reduce((a,b)=>a+b,0)/Math.max(1,xs.length);
function hash(s:string){let h=2166136261;for(const c of s){h^=c.charCodeAt(0);h=Math.imul(h,16777619);}return (h>>>0)/4294967296;}
// Huber IRLS for ln(mcap) ~ a + b*ln(tvl)
function huberFit(rows:Protocol[]){
  let a=0,b=0.7;
  for(let it=0;it<60;it++){
    let sw=0,sx=0,sy=0,sxx=0,sxy=0;
    for(const p of rows){const x=Math.log(p.tvl_usd),y=Math.log(p.mcap_usd!);const r=y-(a+b*x);const w=Math.min(1,3/Math.max(0.05,Math.abs(r)));
      sw+=w;sx+=w*x;sy+=w*y;sxx+=w*x*x;sxy+=w*x*y;}
    const den=sw*sxx-sx*sx; if(!den)break;
    const nb=(sw*sxy-sx*sy)/den, na=(sy-nb*sx)/sw;
    if(Math.abs(na-a)+Math.abs(nb-b)<1e-10){a=na;b=nb;break;} a=na;b=nb;
  }
  // Median-residual shift: recenter the curve on the peer median miss.
  a+=median(rows.map(p=>Math.log(p.mcap_usd!)-(a+b*Math.log(p.tvl_usd))));
  return {a,b};
}
type Terms={category:boolean;growth:boolean;maturity:boolean};
function categoryOffsets(rows:Protocol[],fit:{a:number;b:number}){
  const by=new Map<string,number[]>();
  for(const p of rows){const k=p.category??'Other';const r=Math.log(p.mcap_usd!)-(fit.a+fit.b*Math.log(p.tvl_usd));by.set(k,[...(by.get(k)??[]),r]);}
  const out=new Map<string,number>();
  for(const [k,v] of by) out.set(k, clamp(median(v)*v.length/(v.length+8),-0.8,0.8));
  return out;
}
function predictLn(p:Protocol,fit:{a:number;b:number},off:Map<string,number>,t:Terms){
  let y=fit.a+fit.b*Math.log(Math.max(1,p.tvl_usd));
  if(t.category) y+=off.get(p.category??'Other')??0;
  if(t.growth) y+=0.35*clamp((p.change_7d??0)/100,-0.5,0.5);
  if(t.maturity) y+=0.10*clamp(Math.log1p(ageYears(p))-0.7,-1,1);
  return y;
}
function valueMetrics(rows:Protocol[],fit:{a:number;b:number},off:Map<string,number>,t:Terms){
  const errs=rows.map(p=>Math.log10(Math.exp(predictLn(p,fit,off,t))/p.mcap_usd!));
  return {rmse:Math.sqrt(mean(errs.map(e=>e*e))),miss:Math.pow(10,median(errs.map(Math.abs)))};
}
function splitTests(peers:Protocol[]){
  const blindA=peers.filter(p=>hash(p.slug)<0.5),blindB=peers.filter(p=>hash(p.slug)>=0.5);
  const dated=[...peers].filter(p=>p.listed_at).sort((x,y)=>x.listed_at!.localeCompare(y.listed_at!));
  const wfA=dated.slice(0,Math.floor(dated.length/2)),wfB=dated.slice(Math.floor(dated.length/2));
  const run=(train:Protocol[],test:Protocol[],t:Terms)=>{const f=huberFit(train);return valueMetrics(test,f,categoryOffsets(train,f),t);};
  const base:Terms={category:false,growth:false,maturity:false};
  const tests:Record<string,any>={};
  const kept:Terms={...base};
  for(const term of ['category','growth','maturity'] as const){
    const withT={...base,[term]:true};
    const b0=run(blindA,blindB,base),b1=run(blindA,blindB,withT);
    const w0=run(wfA,wfB,base),w1=run(wfA,wfB,withT);
    const keep=b1.rmse<=b0.rmse&&w1.rmse<=w0.rmse;
    kept[term]=keep;
    tests[term]={blind_rmse:+b1.rmse.toFixed(4),blind_base:+b0.rmse.toFixed(4),wf_rmse:+w1.rmse.toFixed(4),wf_base:+w0.rmse.toFixed(4),kept:keep};
  }
  const full={blind:run(blindA,blindB,kept),walkForward:run(wfA,wfB,kept),blindBase:run(blindA,blindB,base),wfBase:run(wfA,wfB,base)};
  return {kept,tests,full};
}
// Logistic token odds on the full snapshot record (live token recorded vs not).
function oddsFeatures(p:Protocol,catRate:Map<string,number>){
  const era=p.listed_at?clamp((Number(p.listed_at.slice(0,4))-2021)/5,-1,1):0;
  const digit=/\d/.test(p.name)?1:0;
  return [1,(Math.log10(Math.max(1,p.tvl_usd))-7.5),clamp(ageYears(p),0,6)/3,clamp((p.change_7d??0)/100,-0.5,0.5)*2,(catRate.get(p.category??'Other')??0.5)-0.5,Math.min(5,p.chains.length)/5,digit,era];
}
function catRates(rows:Protocol[]){const m=new Map<string,[number,number]>();for(const p of rows){const k=p.category??'Other';const v=m.get(k)??[0,0];v[0]+=isLive(p)?1:0;v[1]++;m.set(k,v);}const out=new Map<string,number>();for(const[k,v]of m)out.set(k,(v[0]+2)/(v[1]+4));return out;}
function trainOdds(rows:Protocol[]){
  const rates=catRates(rows);let w=[0,0,0,0,0,0,0,0];
  for(let it=0;it<900;it++){const g=[0,0,0,0,0,0,0,0];
    for(const p of rows){const x=oddsFeatures(p,rates);const z=x.reduce((s,v,i)=>s+v*w[i]!,0);const pr=1/(1+Math.exp(-z));const e=pr-(isLive(p)?1:0);
      x.forEach((v,i)=>g[i]+=e*v/rows.length);}
    w=w.map((v,i)=>v-0.35*(g[i]!+(i?0.001*v:0)));}
  return {w,rates};
}
function oddsOf(p:Protocol,m:{w:number[];rates:Map<string,number>}){
  const x=oddsFeatures(p,m.rates);const z=x.reduce((s,v,i)=>s+v*m.w[i]!,0);
  return clamp(1/(1+Math.exp(-z)),0.02,0.97);
}
function aucBrier(rows:Protocol[],m:{w:number[];rates:Map<string,number>}){
  const scored=rows.map(p=>({y:isLive(p)?1:0,s:oddsOf(p,m)}));
  const pos=scored.filter(r=>r.y),neg=scored.filter(r=>!r.y);let wins=0;
  for(const a of pos)for(const b of neg)wins+=a.s>b.s?1:a.s===b.s?0.5:0;
  return {auc:+(wins/Math.max(1,pos.length*neg.length)).toFixed(4),brier:+mean(scored.map(r=>(r.s-r.y)**2)).toFixed(4),n:rows.length};
}
function oddsTests(all:Protocol[]){
  const blindA=all.filter(p=>hash(p.slug)<0.5),blindB=all.filter(p=>hash(p.slug)>=0.5);
  const dated=[...all].filter(p=>p.listed_at).sort((x,y)=>x.listed_at!.localeCompare(y.listed_at!));
  const wfA=dated.slice(0,Math.floor(dated.length/2)),wfB=dated.slice(Math.floor(dated.length/2));
  return {blind:aucBrier(blindB,trainOdds(blindA)),walkForward:aucBrier(wfB,trainOdds(wfA))};
}
const GAS:Record<string,number>={Ethereum:6,Solana:0.05,Base:0.4,Arbitrum:0.5,BSC:0.3,Polygon:0.2,Avalanche:0.6,Hyperliquid:0.8,Monad:0.4,Berachain:0.5,Sui:0.1,Aptos:0.1,Tron:1.2,Bitcoin:4};
function farm(p:Protocol,implied:number){
  const ticket=5000,dropShare=0.15,horizonWeeks=12;
  const gross=ticket/Math.max(ticket,p.tvl_usd)*implied*dropShare; // pro-rata share of a 15% farmer allocation
  const chain=p.chains[0]??'Ethereum';const gas=(GAS[chain]??1.5)*9;const hours=1.2;
  const net=gross-gas-30;const perHour=net/hours;
  const verdict=perHour>=20?'FARM':perHour>=-5?'THIN':'SKIP';
  const cat=(p.category??'protocol').toLowerCase();
  const steps=[
    `Open ${p.name} on ${chain} and verify the official app link from the protocol site before connecting a fresh wallet.`,
    `Bridge or buy a $5,000 ticket on ${chain}; budget about $${gas.toFixed(2)} total gas for nine transactions.`,
    `Deposit into the main ${cat} position and keep the position unleveraged so the snapshot TVL share stays measurable.`,
    `Claim and restake rewards weekly for ${horizonWeeks} weeks; log every claim so the farm cost stays auditable.`,
    `Keep a second small interaction each week (swap, vote or rebalance) to show sustained use, not a one-day deposit.`,
    `Track points, quests and announcements weekly; stop adding if the implied value falls below the break-even line.`,
    `At week ${horizonWeeks}, withdraw principal first, then claim any remaining rewards and record the net result.`,
    `If a token launches, compare the airdrop against the $${Math.max(0,gas+30).toFixed(2)} all-in cost before selling or holding.`,
    `Expected value here: $${gross.toFixed(2)} gross on the ticket, $${net.toFixed(2)} net, $${perHour.toFixed(2)} per hands-on hour.`,
  ];
  return {verdict,net:+net.toFixed(2),perHour:+perHour.toFixed(2),gross:+gross.toFixed(2),cost:+(gas+30).toFixed(2),hours,steps};
}
export function buildRadar(snap:Snapshot){
  const all=snap.protocols;
  const rankedPool=all.filter(isRankable),live=all.filter(isLive),aside=all.filter(p=>!isLive(p)&&!isRankable(p));
  const peers=all.filter(p=>p.mcap_usd&&p.mcap_usd>0&&p.tvl_usd>0);
  const vt=splitTests(peers);
  const fit=huberFit(peers),off=categoryOffsets(peers,fit);
  const oddsPool=all.filter(p=>isLive(p)||isRankable(p));
  const oddsModel=trainOdds(oddsPool),ot=oddsTests(oddsPool);
  // Deterministic peer bootstrap (40 resamples) for honest P25-P75 value ranges.
  let seed=123456789; const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
  const bootFits:{a:number;b:number}[]=[];
  for(let i=0;i<40;i++){const sample=peers.map(()=>peers[Math.floor(rand()*peers.length)]!);bootFits.push(huberFit(sample));}
  let rows=rankedPool.map(p=>{
    const launchValue=Math.exp(predictLn(p,fit,off,vt.kept));
    const odds=oddsOf(p,oddsModel);
    const implied=Math.max(1000,Math.round(launchValue*odds));
    const f=farm(p,implied);
    return {slug:p.slug,name:p.name,category:p.category??'Other',chains:p.chains,tvl_usd:p.tvl_usd,change_7d:p.change_7d,
      age_years:+ageYears(p).toFixed(2),watchlist:snap.watchlist.includes(p.slug),token_odds:+odds.toFixed(4),
      launch_value_usd:Math.round(launchValue),implied_value_usd:implied,
      p25_usd:Math.round(bootFits.map(f=>Math.exp(predictLn(p,f,off,vt.kept))*odds).sort((a,b)=>a-b)[10]!),
      p75_usd:Math.round(bootFits.map(f=>Math.exp(predictLn(p,f,off,vt.kept))*odds).sort((a,b)=>a-b)[30]!),
      verdict:f.verdict,net_usd:f.net,net_per_hour:f.perHour,farm_steps:f.steps};
  }).sort((a,b)=>b.implied_value_usd-a.implied_value_usd);
  rows=rows.map((r,i)=>({...r,rank:i+1}));
  const board=rows.map(r=>({slug:r.slug,name:r.name,rank:r.rank,implied_value_usd:r.implied_value_usd,farm_steps:r.farm_steps}));
  const radar={title:'Dusk Signal Radar',as_of:snap.as_of,rows,
    ledger:{total:all.length,ranked:rankedPool.length,live:live.length,set_aside:aside.length,watchlist:snap.watchlist.length,
      watchlist_covered:rows.filter(r=>r.watchlist).length},
    validation:{value_tests:vt.tests,kept_terms:vt.kept,
      blind:{rmse:+vt.full.blind.rmse.toFixed(4),miss:+vt.full.blind.miss.toFixed(2)},
      walk_forward:{rmse:+vt.full.walkForward.rmse.toFixed(4),miss:+vt.full.walkForward.miss.toFixed(2)},
      odds:ot,peers:peers.length,fit:{a:+fit.a.toFixed(4),b:+fit.b.toFixed(4)}},
    early_size:rankedPool.length,live_size:live.length};
  return {board,radar};
}
export function boardIssue(board:any[],snap:Snapshot){
  if(board.length<100)return 'board under 100 rows';
  const slugs=new Set(board.map(r=>r.slug));
  for(const s of snap.watchlist)if(!slugs.has(s))return `watchlist missing ${s}`;
  for(let i=1;i<board.length;i++)if(board[i].implied_value_usd>board[i-1].implied_value_usd)return 'not sorted';
  return null;
}
export function dataScript(radar:any){return `window.RADAR=${JSON.stringify(radar)};\n`;}
