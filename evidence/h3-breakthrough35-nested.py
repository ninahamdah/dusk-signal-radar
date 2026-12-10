# Nested/train-CV pipeline selection per Yuko seq 9429 butir 2.
# Predeclared configs; selection ONLY by inner CV within each outer train.
# Outer blind (A) 10 reps + WF 3 folds reported once. No tuning on (A).
import numpy as np, warnings, statistics, pickle, collections, math, re, os, time
warnings.filterwarnings('ignore')
exec(open('/home/hatch/workspace/goals/garapan-bounty-make-fun-via-tincan/hidden_files/token-radar-dusk/h3-breakthrough32.py').read().split("component('best+graphNN")[0])
# Rel9 class from 32 (defined after split marker)
_src32=open('/home/hatch/workspace/goals/garapan-bounty-make-fun-via-tincan/hidden_files/token-radar-dusk/h3-breakthrough32.py').read()
exec(_src32.split("new signal block (train-only fit) ----------\n")[1].split("def rel9_matrices")[0])
from sklearn.svm import SVC
from sklearn.kernel_approximation import Nystroem
from sklearn.model_selection import StratifiedKFold

COHORT=list(range(16,22))
def build_all(tr,te,rel3w=3.5):
    Xtr,Xte=matrices(tr,te)
    def blk(A,B,w=1.0,clip=None):
        A=A.astype(float); B=B.astype(float)
        if clip: A=np.clip(A,-clip,clip); B=np.clip(B,-clip,clip)
        sc=StandardScaler(); return sc.fit_transform(A)*w, sc.transform(B)*w
    parts=[]
    for p,w,drop in [('num',1,CATOH),('rel',1,CHAINTE|NAMENN),('rel2',1,None),('rel3',rel3w,None)]:
        A,B=Xtr[p],Xte[p]
        if drop is not None:
            keep=[j for j in range(A.shape[1]) if j not in drop]; A,B=A[:,keep],B[:,keep]
        parts.append(blk(A,B,w,clip=3))
    r4=Rel4(tr); parts.append(blk(r4.transform(tr)[:,COHORT],r4.transform(te)[:,COHORT]))
    r5=Rel5(tr); A5,B5=r5.transform(tr),r5.transform(te)
    parts.append(blk(A5[:,23:38],B5[:,23:38]))
    r6=Rel6(tr); parts.append(blk(r6.transform(tr)[:,0:9],r6.transform(te)[:,0:9]))
    parts.append(blk(A5[:,0:23],B5[:,0:23],w=0.5))
    r8=Rel8(tr); cols=list(range(0,6))+[11,12]
    parts.append(blk(r8.transform(tr)[:,cols],r8.transform(te)[:,cols]))
    X=np.hstack([a for a,b in parts]); Xt=np.hstack([b for a,b in parts])
    # graph block
    A=graph_scores(tr,tr); B=graph_scores(tr,te)
    ga,gb=blk(A,B)
    r9=Rel9(tr); ra,rb=blk(r9.transform(tr),r9.transform(te),w=0.5)
    return X,Xt,ga,gb,ra,rb

def predict(cfg,X,y,Xt,ga,gb,ra,rb):
    kind=cfg['kind']
    if cfg.get('gw'): X=np.hstack([X,ga]); Xt=np.hstack([Xt,gb])
    if kind=='rel9': X=np.hstack([X,ra]); Xt=np.hstack([Xt,rb])
    if kind in ('logit','rel9'):
        m=LogisticRegression(C=cfg['C'],max_iter=1000); m.fit(X,y); return m.predict_proba(Xt)[:,1]
    if kind=='nystrom':
        ny=Nystroem(kernel='rbf',gamma=0.005,n_components=100,random_state=3)
        A=ny.fit_transform(X); B=ny.transform(Xt); sc=StandardScaler()
        A=sc.fit_transform(A); B=sc.transform(B)
        m=LogisticRegression(C=0.015,max_iter=1000); m.fit(np.hstack([X,A]),y)
        return m.predict_proba(np.hstack([Xt,B]))[:,1]
    if kind=='svcblend':
        m=LogisticRegression(C=0.015,max_iter=1000); m.fit(X,y); p1=m.predict_proba(Xt)[:,1]
        s=SVC(C=0.1,gamma='scale',probability=True,random_state=3); s.fit(X,y); p2=s.predict_proba(Xt)[:,1]
        return 0.85*p1+0.15*p2
    if kind=='bag':
        rng=np.random.default_rng(5); ps=[]
        for b in range(30):
            fi=rng.choice(X.shape[1],int(0.7*X.shape[1]),replace=False)
            m=LogisticRegression(C=0.015,max_iter=1000); m.fit(X[:,fi],y); ps.append(m.predict_proba(Xt[:,fi])[:,1])
        return np.mean(ps,axis=0)
    if kind=='ranknet':
        m=LogisticRegression(C=0.015,max_iter=1000); m.fit(X,y)
        w=m.coef_[0].copy(); b=float(m.intercept_[0]); rng=np.random.default_rng(11)
        pos=np.where(y==1)[0]; neg=np.where(y==0)[0]
        for ep in range(60):
            pi=rng.choice(pos,4000); ni=rng.choice(neg,4000); D=X[pi]-X[ni]; s=D@w
            g=1/(1+np.exp(np.clip(s,-30,30)))
            w-=0.05*(-(D*g[:,None]).mean(0)+100.0*w/len(y))
        z=Xt@w+b; return 1/(1+np.exp(-np.clip(z,-30,30)))
    raise ValueError(kind)

CONFIGS=[
 {'name':'A logitC.01 r3x3.5 gw1','kind':'logit','C':0.01,'rel3w':3.5,'gw':1},
 {'name':'B logitC.015 r3x3.5 gw1','kind':'logit','C':0.015,'rel3w':3.5,'gw':1},
 {'name':'C logitC.01 r3x2.5 gw0','kind':'logit','C':0.01,'rel3w':2.5,'gw':0},
 {'name':'D logitC.015+rel9x.5','kind':'rel9','C':0.015,'rel3w':3.5,'gw':1},
 {'name':'E nystrom','kind':'nystrom','rel3w':3.5,'gw':1},
 {'name':'F svcblend.15','kind':'svcblend','rel3w':3.5,'gw':1},
 {'name':'G bag30','kind':'bag','rel3w':3.5,'gw':1},
 {'name':'H ranknet','kind':'ranknet','rel3w':3.5,'gw':1},
]
CACHEF='/home/hatch/workspace/goals/garapan-bounty-make-fun-via-tincan/hidden_files/token-radar-dusk/dusk35-inner.pkl'
cache=pickle.load(open(CACHEF,'rb')) if os.path.exists(CACHEF) else {}
def inner_folds(tr,kind):
    y=np.array([is_live(p) for p in tr],float)
    if kind=='blind':
        skf=StratifiedKFold(5,shuffle=True,random_state=20261210)
        return list(skf.split(np.zeros(len(tr)),y))
    # WF: 3 expanding date folds inside train
    idx=sorted(range(len(tr)),key=lambda i:tr[i]['listed_at'])
    n=len(idx); folds=[]
    for q in (0.5,0.7,0.85):
        cut=int(n*q); end=int(n*min(1.0,q+0.15)) if q<0.85 else n
        folds.append((np.array(idx[:cut]),np.array(idx[cut:end])))
    return folds

results={'blind':[],'wf_y':[],'wf_p':[]}
chosen=collections.Counter(); inner_all=collections.defaultdict(list)
for kind,nouter in [('blind',10),('wf',3)]:
    for oi in range(nouter):
        tr,te=rows_for(oi,kind)
        ytr=np.array([is_live(p) for p in tr],float); yte=np.array([is_live(p) for p in te],float)
        scores={c['name']:[] for c in CONFIGS}
        for fi,(itr,ite) in enumerate(inner_folds(tr,kind)):
            key=(kind,oi,fi)
            if key not in cache:
                t0=time.time()
                cache[key]=build_all([tr[j] for j in itr],[tr[j] for j in ite],rel3w=3.5)
                # also rel3w2.5 variant stored separately
                cache[key+(2.5,)]=build_all([tr[j] for j in itr],[tr[j] for j in ite],rel3w=2.5)
                pickle.dump(cache,open(CACHEF,'wb'))
                print('built inner',key,round(time.time()-t0,1),'s',flush=True)
            for cfg in CONFIGS:
                X,Xt,ga,gb,ra,rb=cache[key] if cfg['rel3w']==3.5 else cache[key+(2.5,)]
                p=predict(cfg,X,ytr[itr],Xt,ga,gb,ra,rb)
                scores[cfg['name']].append(auc(ytr[ite],p))
        means={k:float(np.mean(v)) for k,v in scores.items()}
        for k,v in means.items(): inner_all[k].append(v)
        best=max(means,key=means.get); chosen[best]+=1
        cfg=[c for c in CONFIGS if c['name']==best][0]
        # refit chosen on full outer train
        okey=('outer',kind,oi,cfg['rel3w'])
        if okey not in cache:
            cache[okey]=build_all(tr,te,rel3w=cfg['rel3w']); pickle.dump(cache,open(CACHEF,'wb'))
        X,Xt,ga,gb,ra,rb=cache[okey]
        p=predict(cfg,X,ytr,Xt,ga,gb,ra,rb)
        a=auc(yte,p); print(kind,oi,'chosen',best,'inner',{k:round(v,4) for k,v in means.items()},'outerAUC',round(a,4),flush=True)
        if kind=='blind': results['blind'].append((a,brier(yte,p)))
        else: results['wf_y'].extend(yte); results['wf_p'].extend(p)
aucs=[a for a,b in results['blind']]; brs=[b for a,b in results['blind']]
print(f"NESTED blindA {statistics.mean(aucs):.4f} sd{statistics.pstdev(aucs):.4f} min{min(aucs):.4f} max{max(aucs):.4f} Brier{statistics.mean(brs):.4f} | WF {auc(results['wf_y'],results['wf_p']):.4f} Brier{brier(results['wf_y'],results['wf_p']):.4f}")
print('chosen',dict(chosen))
print('inner mean AUC per config (avg over outer):',{k:round(float(np.mean(v)),4) for k,v in inner_all.items()})
