# Fresh new-signal screening (2026-12-10). Written from scratch from snapshot;
# does NOT import/run prior breakthrough scripts. Predeclared blocks, each
# evaluated standalone on locked blind (A) splits + WF pooled. No mcap/symbol/gecko
# features (symbol/gecko only define label). Screening only, no selection claim.
import json, math, re, collections, datetime
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score

snap=json.load(open('/home/hatch/workspace/makefun/token-radar/token-radar-01-kit/input/snapshot.json'))
rows=snap['protocols']
by={r['slug']:r for r in rows}
y_all={r['slug']:1.0 if (r.get('gecko_id') or r.get('symbol')) else 0.0 for r in rows}
splits=json.load(open('/home/hatch/workspace/goals/garapan-bounty-make-fun-via-tincan/hidden_files/token-radar-dusk/blind-splits.json'))

def soundex(s):
    s=re.sub(r'[^A-Za-z]','',s).upper()
    if not s: return '0000'
    codes={**dict.fromkeys('BFPV','1'),**dict.fromkeys('CGJKQSXZ','2'),
           **dict.fromkeys('DT','3'),'L':'4',**dict.fromkeys('MN','5'),'R':'6'}
    out=s[0]; prev=codes.get(s[0],'')
    for ch in s[1:]:
        c=codes.get(ch,'')
        if c and c!=prev: out+=c
        if ch not in 'HW': prev=c
    return (out+'000')[:4]

def te_fit(tr,keyfn,m=20.0):
    agg=collections.defaultdict(lambda:[0.0,0.0]); tot=[0.0,0.0]
    for r in tr:
        k=keyfn(r); agg[k][0]+=y_all[r['slug']]; agg[k][1]+=1
        tot[0]+=y_all[r['slug']]; tot[1]+=1
    prior=tot[0]/tot[1]
    return {k:(v[0]+m*prior)/(v[1]+m) for k,v in agg.items()},prior

class Block:
    def __init__(self,name): self.name=name
    def fit(self,tr): return self
    def transform(self,rs): raise NotImplementedError

class Phonetic(Block):
    def fit(self,tr):
        self.te1,self.p1=te_fit(tr,lambda r:soundex(r['name']))
        self.te2,self.p2=te_fit(tr,lambda r:re.sub(r'[^aeiou]','',r['name'].lower())[:4] or '-')
        self.te3,self.p3=te_fit(tr,lambda r:soundex(r['slug']))
        return self
    def transform(self,rs):
        out=[]
        for r in rs:
            nm=r['name']; low=nm.lower()
            out.append([self.te1.get(soundex(nm),self.p1),
                        self.te2.get(re.sub(r'[^aeiou]','',low)[:4] or '-',self.p2),
                        self.te3.get(soundex(r['slug']),self.p3),
                        sum(c in 'aeiou' for c in low)/max(1,len(low)),
                        len(re.findall(r'[bcdfghjklmnpqrstvwxyz]{3,}',low)),
                        1.0 if re.search(r'(.)\1',low) else 0.0])
        return np.array(out,float)

class Calendar(Block):
    def fit(self,tr):
        self.te,self.p=te_fit(tr,lambda r:(r['listed_at'] or '0000-00')[:7][5:7])
        self.te2,self.p2=te_fit(tr,lambda r:(r['listed_at'] or '')[:4]+'-'+(r['listed_at'] or '0000-00')[5:7])
        return self
    def transform(self,rs):
        out=[]
        for r in rs:
            d=r['listed_at']
            if d:
                dt=datetime.date.fromisoformat(d); mo,dom,dow=dt.month,dt.day,dt.weekday()
            else: mo,dom,dow=0,0,0
            out.append([math.sin(2*math.pi*mo/12),math.cos(2*math.pi*mo/12),
                        math.sin(2*math.pi*dow/7),math.cos(2*math.pi*dow/7),
                        dom/31.0,1.0 if dow>=5 else 0.0,
                        self.te.get(f'{mo:02d}',self.p),
                        self.te2.get((d or '')[:7],self.p2)])
        return np.array(out,float)

class ChainStruct(Block):
    def fit(self,tr):
        cnt=collections.Counter(c for r in tr for c in r['chains'])
        self.cnt=cnt; self.n=len(tr)
        catmed={}
        bycat=collections.defaultdict(list)
        for r in tr: bycat[r['category']].append(len(r['chains']))
        self.catmed={k:float(np.median(v)) for k,v in bycat.items()}
        self.gmed=float(np.median([len(r['chains']) for r in tr]))
        return self
    def transform(self,rs):
        out=[]
        for r in rs:
            ch=r['chains']; pops=[self.cnt.get(c,0)/self.n for c in ch] or [0]
            out.append([len(ch),math.log1p(len(ch)),
                        len(ch)-self.catmed.get(r['category'],self.gmed),
                        min(pops),max(pops),float(np.mean(pops)),
                        sum(1 for p in pops if p<0.02),sum(1 for p in pops if p>0.3),
                        1.0 if len(ch)==1 else 0.0])
        return np.array(out,float)

class SlugName(Block):
    def transform(self,rs):
        out=[]
        for r in rs:
            st=set(r['slug'].split('-')); nt=set(re.findall(r'[a-z0-9]+',r['name'].lower()))
            out.append([len(st&nt)/max(1,len(st|nt)),len(r['slug'])-len(r['name']),
                        len(st),max((len(t) for t in st),default=0),
                        1.0 if r['name'].isupper() else 0.0,
                        1.0 if any(c.isdigit() for c in r['name']) else 0.0,
                        1.0 if re.search(r'[a-z][A-Z]',r['name']) else 0.0,
                        sum(c.isupper() for c in r['name'])/max(1,len(r['name']))])
        return np.array(out,float)

class Morph(Block):
    def fit(self,tr):
        self.tes=[]
        for n in (2,3,4):
            self.tes.append(te_fit(tr,lambda r,n=n:re.sub(r'[^a-z]','',r['name'].lower())[-n:] or '-'))
            self.tes.append(te_fit(tr,lambda r,n=n:re.sub(r'[^a-z]','',r['name'].lower())[:n] or '-'))
        return self
    def transform(self,rs):
        out=[]
        for r in rs:
            s=re.sub(r'[^a-z]','',r['name'].lower()); feats=[]
            i=0
            for n in (2,3,4):
                for key in (s[-n:] or '-',s[:n] or '-'):
                    te,p=self.tes[i]; feats.append(te.get(key,p)); i+=1
            out.append(feats)
        return np.array(out,float)

BLOCKS=[Phonetic('phonetic'),Calendar('calendar'),ChainStruct('chainstruct'),
        SlugName('slugname'),Morph('morphology')]

def eval_block(make):
    aucs=[]
    for rep in splits['repetitions']:
        tr=[by[s] for s in rep['train']]; te=[by[s] for s in rep['test']]
        b=make().fit(tr); X=b.transform(tr); Xt=b.transform(te)
        sc=StandardScaler(); X=sc.fit_transform(X); Xt=sc.transform(Xt)
        m=LogisticRegression(C=1.0,max_iter=1000)
        m.fit(X,[y_all[r['slug']] for r in tr])
        p=m.predict_proba(Xt)[:,1]
        aucs.append(roc_auc_score([y_all[r['slug']] for r in te],p))
    # WF pooled: cutoffs per splits definition
    folds=[('2023-12-31',None),('2024-12-31',None),('2025-01-13','2025-01-23')]
    ys=[];ps=[]
    dated=sorted([r for r in rows if r['listed_at']],key=lambda r:r['listed_at'])
    bounds=[('2023-12-31','2024-12-31'),('2024-12-31','2025-01-13'),('2025-01-23','9999')]
    trains=['2023-12-31','2024-12-31','2025-01-13']
    for tcut,(lo,hi) in zip(trains,bounds):
        tr=[r for r in dated if r['listed_at']<=tcut]
        te=[r for r in dated if lo<r['listed_at']<=hi] if hi!='9999' else [r for r in dated if r['listed_at']>=lo]
        if not te: continue
        b=make().fit(tr); X=b.transform(tr); Xt=b.transform(te)
        sc=StandardScaler(); X=sc.fit_transform(X); Xt=sc.transform(Xt)
        m=LogisticRegression(C=1.0,max_iter=1000)
        m.fit(X,[y_all[r['slug']] for r in tr])
        ps.extend(m.predict_proba(Xt)[:,1]); ys.extend(y_all[r['slug']] for r in te)
    return float(np.mean(aucs)),float(np.std(aucs)),roc_auc_score(ys,ps)

for b in BLOCKS:
    cls=type(b)
    a,sd,wf=eval_block(lambda cls=cls,name=b.name: cls(name))
    print(f"{b.name}: blindA {a:.4f} sd {sd:.4f} WF {wf:.4f}",flush=True)
