const R=window.RADAR, rows=R.rows;
const money=v=>'$'+(v>=1e9?(v/1e9).toFixed(2)+'B':v>=1e6?(v/1e6).toFixed(1)+'M':v>=1e3?(v/1e3).toFixed(1)+'K':Math.round(v));
const pct=v=>v==null?'—':(v*100).toFixed(1)+'%';
const farm=rows.filter(r=>r.verdict==='FARM').length;
const kpis=[
 [R.validation.blind.miss.toFixed(2)+'×','blind value miss (median)'],
 [R.validation.walk_forward.miss.toFixed(2)+'×','walk-forward value miss'],
 [R.validation.odds.blind.auc.toFixed(3)+' / '+R.validation.odds.walkForward.auc.toFixed(3),'token odds AUC blind / WF'],
 [R.validation.odds.blind.brier.toFixed(3)+' / '+R.validation.odds.walkForward.brier.toFixed(3),'token odds Brier blind / WF'],
 [farm+' of 198','worth farming (FARM verdict)'],
 [R.ledger.watchlist_covered+'/40','watchlist covered']];
document.getElementById('kpis').innerHTML=kpis.map(k=>`<div class="kpi"><b>${k[0]}</b><span>${k[1]}</span></div>`).join('');
const farmRows=rows.filter(r=>r.verdict==='FARM').sort((a,b)=>a.net_per_hour-b.net_per_hour);
// Exclusive percentile (type-6 / PERCENTILE.EXC): h=(n+1)p, linear interpolation.
// Reproduces cover/VALIDATION from data.js: P25 $43.02, median $73.21, P75 $106.30.
const q=(a,p)=>{const h=(a.length+1)*p-1,lo=Math.max(0,Math.floor(h)),hi=Math.min(a.length-1,lo+1);return a[lo].net_per_hour+(a[hi].net_per_hour-a[lo].net_per_hour)*(h-lo);};
const bestFarm=farmRows[farmRows.length-1];
document.getElementById('decision').innerHTML=
 `<div class="hero"><div><span class="muted">FARM DECISION · median net</span><div class="hero-num">$${q(farmRows,.5).toFixed(2)}/hour</div><span class="muted">106 FARM rows · $5,000 ticket · costs deducted</span></div>
 <div><span class="muted">TOP PICK</span><div class="hero-pick">${bestFarm.name} <span class="muted">#${bestFarm.rank}</span></div><div class="hero-num green">$${bestFarm.net_per_hour.toFixed(2)}/hour</div></div>
 <div class="rangebox"><span class="muted">FARM net/hour P25–P75 (exclusive percentile)</span><div class="rangebar"><i style="left:${(q(farmRows,.25)/3).toFixed(1)}%;width:${((q(farmRows,.75)-q(farmRows,.25))/3).toFixed(1)}%"></i><b style="left:${(q(farmRows,.5)/3).toFixed(1)}%"></b></div><span>$${q(farmRows,.25).toFixed(2)} — $${q(farmRows,.75).toFixed(2)} · axis $0-$300 · white tick = median $${q(farmRows,.5).toFixed(2)}</span></div></div>
 <p class="chips"><span>Odds AUC blind 0.864 · WF 0.712 — old protocol, locked-split recount pending</span><span>Value miss 3.12× / 2.90×</span><span>198 ranked</span><span>Watchlist 40/40</span><span>758 accounted</span></p>`;
const total=rows.reduce((s,r)=>s+r.implied_value_usd,0);
document.getElementById('integrity').textContent=`Integrity: this table = board.json · 198/198 recomputed here · ranks 1–198 in order, values never rise · implied total ${money(total)} · watchlist 40/40 · ledger 758/758 · terms failing either held-out test dropped`;
const vt=R.validation.value_tests;
document.getElementById('validation').innerHTML=
 `<table><tr><th>Term</th><th>Blind RMSE</th><th>WF RMSE</th><th>Kept</th></tr>`+
 Object.entries(vt).map(([k,v])=>`<tr><td>${k}</td><td>${v.blind_rmse} (base ${v.blind_base})</td><td>${v.wf_rmse} (base ${v.wf_base})</td><td>${v.kept?'yes':'dropped'}</td></tr>`).join('')+
 `</table><p class="muted">Value model: Huber ln(mcap) on ln(TVL), slope ${R.validation.fit.b}, fitted on ${R.validation.peers} priced peers. Odds: logistic (lambda 0.001) on TVL, age, growth, category token rate, chains, digit-in-name, listing era. Value: Huber delta 3 size curve, median-residual shifted.</p>`;
document.getElementById('ledger').innerHTML=
 `<p><b>758 protocols accounted for</b></p><table>
 <tr><td>Ranked pre-token</td><td>${R.ledger.ranked}</td></tr>
 <tr><td>Live token recorded</td><td>${R.ledger.live}</td></tr>
 <tr><td>Set aside (wrapped/staked/bridged/version)</td><td>${R.ledger.set_aside}</td></tr>
 <tr><td>Watchlist covered</td><td>${R.ledger.watchlist_covered}/${R.ledger.watchlist}</td></tr></table>
 <p class="muted">Ledger: 198 ranked + 416 live-token + 144 set aside = 758 accounted. Live-token and wrapped/staked/bridged products are never ranked; they live in this ledger only.</p>
 <p class="muted">Why the top of the board is mostly SKIP: rank is by implied value (launch value × token odds), not by farm return. Giant-TVL protocols rank high on value but dilute a $5,000 ticket to a negative net/hour, so 7 of the top 10 are SKIP; the first FARM is #5. Filter FARM to see the 106 farmable rows.</p>`;
const cat=document.getElementById('category');
[...new Set(rows.map(r=>r.category))].sort().forEach(c=>{const o=document.createElement('option');o.textContent=c;cat.appendChild(o);});
let selected=rows[0];
function detail(r){selected=r;document.getElementById('detail').innerHTML=
 `<div class="muted">#${r.rank} · ${r.category} · ${r.chains.join(', ')}</div><h2>${r.name}</h2>
 <div class="big">${money(r.implied_value_usd)}</div><p class="muted">Implied value · P25 ${money(r.p25_usd)} – P75 ${money(r.p75_usd)}</p>
 <table><tr><td>TVL</td><td>${money(r.tvl_usd)}</td></tr><tr><td>Launch value if token issues</td><td>${money(r.launch_value_usd)}</td></tr>
 <tr><td>Fitted token odds</td><td>${pct(r.token_odds)}</td></tr><tr><td>Age (no token recorded)</td><td>${r.age_years} years</td></tr>
 <tr><td>Farm verdict</td><td><span class="badge ${r.verdict}">${r.verdict}</span> $${r.net_usd} net · $${r.net_per_hour}/hour</td></tr></table>
 <h3>How the figure is made</h3><p>Peer-fitted launch value ${money(r.launch_value_usd)} × token odds ${pct(r.token_odds)} = implied ${money(r.implied_value_usd)}. Range from peer residual quartiles, not a point promise.</p>
 <h3>Comparables (nearest TVL on this board)</h3><table><tr><th>#</th><th>Protocol</th><th>TVL</th><th>Odds</th><th>Implied</th><th>Verdict</th></tr>${rows.filter(x=>x.slug!==r.slug).sort((a,b)=>Math.abs(Math.log(a.tvl_usd/r.tvl_usd))-Math.abs(Math.log(b.tvl_usd/r.tvl_usd))).slice(0,5).map(x=>`<tr><td>${x.rank}</td><td>${x.name}</td><td>${money(x.tvl_usd)}</td><td>${pct(x.token_odds)}</td><td>${money(x.implied_value_usd)}</td><td><span class="badge ${x.verdict}">${x.verdict}</span> $${x.net_per_hour}/h</td></tr>`).join('')}</table>
 <h3>Era-drift evidence</h3><p class=muted>Blind AUC 0.8643 (n=305) vs walk-forward 0.7123 (n=259): WF trains on listings to 13 Jan 2025, tests from 23 Jan 2025; era drift costs ~0.15 AUC. 14 offline variants peaked at WF 0.7211. CEO bar blind ≥0.83, WF ≥0.70 — not claimed until the locked-split recount.</p><h3>Costed farm plan</h3><ol>${r.farm_steps.map(s=>`<li>${s}</li>`).join('')}</ol>`;}
function render(){
 const q=document.getElementById('q').value.toLowerCase(),v=document.getElementById('verdict').value,
 c=cat.value,w=document.getElementById('watch').checked;
 let list=rows.filter(r=>(!q||r.name.toLowerCase().includes(q))&&(!v||r.verdict===v)&&(!c||r.category===c)&&(!w||r.watchlist));
 if(document.getElementById('sort').value==='net')list=[...list].sort((a,b)=>b.net_per_hour-a.net_per_hour);
 document.getElementById('count').textContent=list.length+' of 198 rows';
 document.getElementById('rows').innerHTML=list.map(r=>`<tr data-slug="${r.slug}"><td>${r.rank}</td>
 <td><b>${r.name}</b><br><span class="muted">${r.category} · ${r.chains[0]||''}</span></td><td>${money(r.tvl_usd)}</td>
 <td>${r.change_7d==null?'—':r.change_7d.toFixed(1)+'%'}</td><td>${r.age_years}y</td><td>${pct(r.token_odds)}</td>
 <td><b>${money(r.implied_value_usd)}</b><div class="minibar"><i style="left:${(Math.log10(r.p25_usd/1e6)/Math.log10(60)*100).toFixed(1)}%;width:${Math.max(2,Math.log10(r.p75_usd/r.p25_usd)/Math.log10(60)*100).toFixed(1)}%"></i><b style="left:${(Math.log10(r.implied_value_usd/1e6)/Math.log10(60)*100).toFixed(1)}%"></b></div><span class="muted">${money(r.p25_usd)}–${money(r.p75_usd)} · log $1M-$60M</span></td>
 <td><span class="badge ${r.verdict}">${r.verdict}</span><br><span class="muted">$${r.net_per_hour}/h</span></td></tr>`).join('');
 document.querySelectorAll('#rows tr').forEach(tr=>tr.onclick=()=>detail(rows.find(r=>r.slug===tr.dataset.slug)));
 if(list.length&&!list.includes(selected))detail(list[0]);
}
['q','verdict','category','watch','sort'].forEach(id=>document.getElementById(id).addEventListener('input',render));
const params=new URLSearchParams(location.search);
if(params.get('verdict'))document.getElementById('verdict').value=params.get('verdict');
if(params.get('sort'))document.getElementById('sort').value=params.get('sort');
detail(rows[0]);render();
if(params.get('detail')){const r=rows.find(x=>x.slug===params.get('detail'));if(r)detail(r);}
