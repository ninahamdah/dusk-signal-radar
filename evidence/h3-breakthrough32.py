import numpy as np, warnings, statistics, pickle, collections, math, re, os
warnings.filterwarnings('ignore')
exec(open('/home/hatch/workspace/goals/garapan-bounty-make-fun-via-tincan/hidden_files/token-radar-dusk/h3-breakthrough31.py').read().split("component('best month")[0])
from datetime import date as _date
def rows_for(i,kind):
    if kind=='blind':
        rep=splits['repetitions'][i]; return [by[s] for s in rep['train']],[by[s] for s in rep['test']]
    dated=[p for p in protos if p.get('listed_at')]
    def d(p): return _date.fromisoformat(p['listed_at'][:10])
    folds=[(_date(2023,12,31),_date(2024,1,11),_date(2024,12,31)),(_date(2024,12,31),_date(2025,1,11),_date(2025,1,13)),(_date(2025,1,13),_date(2025,1,23),_date(9999,12,31))]
    cut,ts,te_=folds[i]; return [p for p in dated if d(p)<=cut],[p for p in dated if ts<=d(p)<=te_]
# graph_scores also defined after split in 31; pull it by exec of that section
_src=open('/home/hatch/workspace/goals/garapan-bounty-make-fun-via-tincan/hidden_files/token-radar-dusk/h3-breakthrough31.py').read()
exec(_src.split("# label propagation graph")[1].split("# graph as extra block")[0].split("def graph_scores",1)[1].join(["def graph_scores",""]))

# cache best X + graph block per split
CACHE={}
def get_best(i,kind,rel3w=3.5):
    k=(i,kind,rel3w)
    if k not in CACHE: CACHE[k]=best_X(i,kind,rel3w=rel3w)
    return CACHE[k]
GRAPH={}
def get_graph(i,kind):
    k=(i,kind)
    if k not in GRAPH:
        tr,te=rows_for(i,kind); GRAPH[k]=(graph_scores(tr,tr),graph_scores(tr,te))
    return GRAPH[k]
def assemble(i,kind,rel3w=3.5,gw=1.0,extra=None):
    X,y,Xte=get_best(i,kind,rel3w)
    X=X.copy(); Xte=Xte.copy()
    if gw:
        A,B=get_graph(i,kind); sc=StandardScaler()
        X=np.hstack([X,sc.fit_transform(A)*gw]); Xte=np.hstack([Xte,sc.transform(B)*gw])
    if extra:
        for mats,w,cols in extra:
            A,B=mats[kind][i]
            if cols is not None: A,B=A[:,cols],B[:,cols]
            sc=StandardScaler(); X=np.hstack([X,sc.fit_transform(A)*w]); Xte=np.hstack([Xte,sc.transform(B)*w])
    return X,y,Xte
def logit_fp(**kw):
    C=kw.pop('C',0.01)
    def fp(i,kind):
        X,y,Xte=assemble(i,kind,**kw)
        m=LogisticRegression(C=C,max_iter=1000); m.fit(X,y); return m.predict_proba(Xte)[:,1]
    return fp

component('best+graphNN x1 (repro)',logit_fp())
# fine-tune grid
for C in (0.006,0.008,0.012,0.015):
    component(f'ft C={C}',logit_fp(C=C))
for w in (3.0,3.25,3.75,4.0):
    component(f'ft rel3x{w}',logit_fp(rel3w=w))
for gw in (0.0,1.5,2.0,3.0):
    component(f'ft graphx{gw}',logit_fp(gw=gw))

# ---------- rel9 new signal block (train-only fit) ----------
def name_feats(p):
    nm=p['name']; sl=p['slug']; s=nm.lower()
    letters=[c for c in s if c.isalpha()]; n=max(1,len(letters))
    vowels=sum(c in 'aeiou' for c in letters)
    toks=sl.split('-'); ntoks=nm.split()
    cnt=collections.Counter(letters); ent=-sum((v/n)*math.log2(v/n) for v in cnt.values()) if letters else 0
    # consonant cluster max
    mx=cur=0
    for c in s:
        if c.isalpha() and c not in 'aeiou': cur+=1; mx=max(mx,cur)
        else: cur=0
    upper=sum(c.isupper() for c in nm)/max(1,len(nm))
    camel=1.0 if re.search(r'[a-z][A-Z]',nm) else 0.0
    allcaps=1.0 if any(len(t)>=2 and t.isupper() for t in ntoks) else 0.0
    digits=sum(c.isdigit() for c in nm)
    # name vs slug token mismatch
    nset=set(re.findall(r'[a-z0-9]+',s)); sset=set(toks)
    jac=len(nset&sset)/max(1,len(nset|sset))
    return [vowels/n, ent/4, mx/5, upper, camel, allcaps, digits/3,
            np.mean([len(t) for t in toks])/8, max(len(t) for t in toks)/12,
            min(len(t) for t in toks)/5, jac, len(set(letters))/20,
            1.0 if nm==nm.title() else 0.0, 1.0 if '-' in nm else 0.0,
            sum(c in 'xyzqk' for c in letters)/n]
class Rel9:
    def __init__(self,tr):
        self.prior=np.mean([is_live(p) for p in tr]); self.tr=tr
        def med(keyfn,valfn):
            agg=collections.defaultdict(list)
            for p in tr:
                for k in keyfn(p): agg[k].append(valfn(p))
            return {k:float(np.median(v)) for k,v in agg.items()}, float(np.median([valfn(p) for p in tr]))
        lt=lambda p: math.log10(max(1,p['tvl_usd']))
        self.cat_lt,self.g_lt=med(lambda p:[p.get('category') or 'Other'],lt)
        self.chain_lt,_=med(lambda p:list(set(p.get('chains') or [])),lt)
        self.era_lt,_=med(lambda p:[p['listed_at'][:4] if p.get('listed_at') else 'nodate'],lt)
        ch=lambda p: clamp((p.get('change_7d') or 0),-100,500)
        self.cat_ch,self.g_ch=med(lambda p:[p.get('category') or 'Other'],ch)
        # sorted change for ranks
        def sorted_by(keyfn,valfn):
            agg=collections.defaultdict(list)
            for p in tr:
                for k in keyfn(p): agg[k].append(valfn(p))
            return {k:np.sort(v) for k,v in agg.items()}
        self.cat_ch_s=sorted_by(lambda p:[p.get('category') or 'Other'],ch)
        self.chain_ch_s=sorted_by(lambda p:list(set(p.get('chains') or [])),ch)
        self.cat_n=collections.Counter(p.get('category') or 'Other' for p in tr)
        self.chain_n=collections.Counter(c for p in tr for c in set(p.get('chains') or []))
        # chain first appearance + category first
        def first(keyfn):
            agg={}
            for p in tr:
                if not p.get('listed_at'): continue
                y=yr_frac(p)
                for k in keyfn(p): agg[k]=min(agg.get(k,9e9),y)
            return agg
        self.chain_first=first(lambda p:list(set(p.get('chains') or [])))
        self.cat_first=first(lambda p:[p.get('category') or 'Other'])
        # listing burst: train dates per cat/chain
        def dates(keyfn):
            agg=collections.defaultdict(list)
            for p in tr:
                if not p.get('listed_at'): continue
                for k in keyfn(p): agg[k].append(yr_frac(p))
            return {k:np.sort(v) for k,v in agg.items()}
        self.cat_dates=dates(lambda p:[p.get('category') or 'Other'])
        self.chain_dates=dates(lambda p:list(set(p.get('chains') or [])))
        self.all_dates=np.sort([yr_frac(p) for p in tr if p.get('listed_at')])
        # chain combo TE + primary chain TE smooth 3/15
        self.combo_te,_=te_map(tr,lambda p:['+'.join(sorted(set(p.get('chains') or []))) or '-'],6)
        self.prim_te3,_=te_map(tr,lambda p:[p['chains'][0] if p.get('chains') else '-'],3)
        self.prim_te15,_=te_map(tr,lambda p:[p['chains'][0] if p.get('chains') else '-'],15)
        self.n=len(tr)
    def _rank(self,arrs,keys,v):
        vals=[]
        for k in keys:
            a=arrs.get(k)
            if a is not None and len(a): vals.append(np.searchsorted(a,v)/len(a))
        return float(np.mean(vals)) if vals else 0.5
    def _burst(self,arrs,keys,y,days):
        if not y: return 0.0
        vals=[]
        for k in keys:
            a=arrs.get(k)
            if a is None: continue
            lo=np.searchsorted(a,y-days/365); hi=np.searchsorted(a,y+days/365)
            vals.append((hi-lo)/max(1,len(a)))
        return float(np.mean(vals)) if vals else 0.0
    def transform(self,rows):
        X=[]
        for p in rows:
            cat=p.get('category') or 'Other'; chs=list(set(p.get('chains') or []))
            lt=math.log10(max(1,p['tvl_usd'])); y=yr_frac(p)
            era=p['listed_at'][:4] if p.get('listed_at') else 'nodate'
            chg=p.get('change_7d') or 0
            mant=lt-math.floor(lt)
            f=name_feats(p)
            f+=[mant, math.sin(2*math.pi*mant), math.cos(2*math.pi*mant),
                lt-self.cat_lt.get(cat,self.g_lt),
                lt-(np.mean([self.chain_lt.get(c,self.g_lt) for c in chs]) if chs else self.g_lt),
                lt-self.era_lt.get(era,self.g_lt),
                math.log1p(self.cat_n.get(cat,0))/5,
                np.mean([math.log1p(self.chain_n.get(c,0)) for c in chs])/5 if chs else 0,
                np.mean([1.0/math.sqrt(1+self.chain_n.get(c,0)) for c in chs]) if chs else 0,
                (y-np.mean([self.chain_first.get(c,y or 2023) for c in chs]))/3 if chs and y else 0,
                (y-self.cat_first.get(cat,y or 2023))/3 if y else 0,
                self._burst(self.cat_dates,[cat],y,90), self._burst(self.cat_dates,[cat],y,365),
                self._burst(self.chain_dates,chs,y,90),
                (np.searchsorted(self.all_dates,(y or 2023)+90/365)-np.searchsorted(self.all_dates,(y or 2023)-90/365))/max(1,len(self.all_dates)) if y else 0,
                self.combo_te.get('+'.join(sorted(chs)) or '-',self.prior)-0.5,
                self.prim_te3.get(p['chains'][0] if p.get('chains') else '-',self.prior)-0.5,
                self.prim_te15.get(p['chains'][0] if p.get('chains') else '-',self.prior)-0.5,
                # change transforms
                math.copysign(math.log1p(abs(chg))/4,chg), 1.0 if chg>20 else 0.0,
                1.0 if chg<-20 else 0.0, 1.0 if abs(chg)<1 else 0.0,
                self._rank(self.cat_ch_s,[cat],clamp(chg,-100,500)),
                self._rank(self.chain_ch_s,chs,clamp(chg,-100,500)),
                clamp(chg,-100,500)-self.cat_ch.get(cat,self.g_ch),
                ]
            # date seasonality
            if p.get('listed_at'):
                d=_date.fromisoformat(p['listed_at'][:10])
                f+=[math.sin(2*math.pi*d.timetuple().tm_yday/365),math.cos(2*math.pi*d.timetuple().tm_yday/365),
                    d.weekday()/6, d.day/31]
            else: f+=[0,0,0.5,0.5]
            X.append(f)
        return np.array(X,float)
def rel9_matrices():
    if os.path.exists('/tmp/dusk32-rel9.pkl'): return pickle.load(open('/tmp/dusk32-rel9.pkl','rb'))
    out={'blind':[],'wf':[]}
    for rep in splits['repetitions']:
        tr=[by[s] for s in rep['train']]; te=[by[s] for s in rep['test']]
        r=Rel9(tr); out['blind'].append((r.transform(tr),r.transform(te)))
    for i in range(3):
        tr,te=rows_for(i,'wf'); r=Rel9(tr); out['wf'].append((r.transform(tr),r.transform(te)))
    pickle.dump(out,open('/tmp/dusk32-rel9.pkl','wb')); return out
rel9=rel9_matrices(); print('rel9',rel9['blind'][0][0].shape,flush=True)
for w in (0.5,1.0,1.5):
    component(f'best+graph+rel9 x{w}',logit_fp(extra=[(rel9,w,None)]))
component('best+graph+rel9[name] x1',logit_fp(extra=[(rel9,1.0,list(range(0,15)))]))
component('best+graph+rel9[noname] x1',logit_fp(extra=[(rel9,1.0,list(range(15,44)))]))
pickle.dump(preds,open('/tmp/dusk32-preds.pkl','wb'))
