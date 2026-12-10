# Morphology integration, predeclared (Yuko seq 9471): morph block/weights
# declared in advance, selection ONLY nested/train-CV inner, outer blind (A)
# 10 reps + WF 3 folds reported once. Morph = TE name prefix/suffix 2-4
# (standalone 0.6648/0.7146 seq 9469; selection bias disclosed).
# Configs: original 8 (seq 9467) + 4 morph variants declared here.
import numpy as np, warnings, statistics, pickle, collections, re, os, time
warnings.filterwarnings('ignore')
D='/home/hatch/workspace/goals/garapan-bounty-make-fun-via-tincan/hidden_files/token-radar-dusk/'
_src=open(D+'h3-breakthrough35-nested.py').read()
exec(_src.split("results={'blind'")[0])  # build_all, predict, CONFIGS, cache, inner_folds

def morph_matrices(tr,te):
    # TE prefix/suffix 2-4 of alpha-only lowercase name, m=20 smoothing, train-only
    def clean(r): return re.sub(r'[^a-z]','',r['name'].lower())
    tes=[]
    for n in (2,3,4):
        for side in ('suf','pre'):
            agg=collections.defaultdict(lambda:[0.0,0.0]); tot=[0.0,0.0]
            for r in tr:
                s=clean(r); k=(s[-n:] if side=='suf' else s[:n]) or '-'
                y=is_live(r); agg[k][0]+=y; agg[k][1]+=1; tot[0]+=y; tot[1]+=1
            prior=tot[0]/tot[1]
            tes.append((n,side,{k:(v[0]+20*prior)/(v[1]+20) for k,v in agg.items()},prior))
    def feats(rs):
        out=[]
        for r in rs:
            s=clean(r); row=[]
            for n,side,te,prior in tes:
                k=(s[-n:] if side=='suf' else s[:n]) or '-'
                row.append(te.get(k,prior))
            out.append(row)
        return np.array(out,float)
    A,B=feats(tr),feats(te)
    sc=StandardScaler(); return sc.fit_transform(A),sc.transform(B)

CONFIGS36=CONFIGS+[
 {'name':'I logitC.01+morphx.5','kind':'logit','C':0.01,'rel3w':3.5,'gw':1,'morph':0.5},
 {'name':'J logitC.01+morphx1','kind':'logit','C':0.01,'rel3w':3.5,'gw':1,'morph':1.0},
 {'name':'K logitC.015+morphx.5','kind':'logit','C':0.015,'rel3w':3.5,'gw':1,'morph':0.5},
 {'name':'L svcblend+morphx.5','kind':'svcblend','rel3w':3.5,'gw':1,'morph':0.5},
]
MCACHEF=D+'dusk36-morph.pkl'
mcache=pickle.load(open(MCACHEF,'rb')) if os.path.exists(MCACHEF) else {}
def morph_for(key,tr,te):
    if key not in mcache:
        mcache[key]=morph_matrices(tr,te); pickle.dump(mcache,open(MCACHEF,'wb'))
    return mcache[key]

def predict36(cfg,X,y,Xt,ga,gb,ra,rb,ma,mb):
    if cfg.get('morph'):
        X=np.hstack([X,ma*cfg['morph']]); Xt=np.hstack([Xt,mb*cfg['morph']])
    return predict(cfg,X,y,Xt,ga,gb,ra,rb)

results={'blind':[],'wf_y':[],'wf_p':[]}
chosen=collections.Counter(); inner_all=collections.defaultdict(list)
for kind,nouter in [('blind',10),('wf',3)]:
    for oi in range(nouter):
        tr,te=rows_for(oi,kind)
        ytr=np.array([is_live(p) for p in tr],float); yte=np.array([is_live(p) for p in te],float)
        scores={c['name']:[] for c in CONFIGS36}
        for fi,(itr,ite) in enumerate(inner_folds(tr,kind)):
            key=(kind,oi,fi)
            if key not in cache:
                cache[key]=build_all([tr[j] for j in itr],[tr[j] for j in ite],rel3w=3.5)
                cache[key+(2.5,)]=build_all([tr[j] for j in itr],[tr[j] for j in ite],rel3w=2.5)
                pickle.dump(cache,open(CACHEF,'wb'))
            ma,mb=morph_for(key,[tr[j] for j in itr],[tr[j] for j in ite])
            for cfg in CONFIGS36:
                X,Xt,ga,gb,ra,rb=cache[key] if cfg['rel3w']==3.5 else cache[key+(2.5,)]
                p=predict36(cfg,X,ytr[itr],Xt,ga,gb,ra,rb,ma,mb)
                scores[cfg['name']].append(auc(ytr[ite],p))
        means={k:float(np.mean(v)) for k,v in scores.items()}
        for k,v in means.items(): inner_all[k].append(v)
        best=max(means,key=means.get); chosen[best]+=1
        cfg=[c for c in CONFIGS36 if c['name']==best][0]
        okey=('outer',kind,oi,cfg['rel3w'])
        if okey not in cache:
            cache[okey]=build_all(tr,te,rel3w=cfg['rel3w']); pickle.dump(cache,open(CACHEF,'wb'))
        X,Xt,ga,gb,ra,rb=cache[okey]
        ma,mb=morph_for(('outer',kind,oi),tr,te)
        p=predict36(cfg,X,ytr,Xt,ga,gb,ra,rb,ma,mb)
        a=auc(yte,p); print(kind,oi,'chosen',best,'inner',{k:round(v,4) for k,v in means.items()},'outerAUC',round(a,4),flush=True)
        if kind=='blind': results['blind'].append((a,brier(yte,p)))
        else: results['wf_y'].extend(yte); results['wf_p'].extend(p)
aucs=[a for a,b in results['blind']]; brs=[b for a,b in results['blind']]
print(f"MORPH-NESTED blindA {statistics.mean(aucs):.4f} sd{statistics.pstdev(aucs):.4f} min{min(aucs):.4f} max{max(aucs):.4f} Brier{statistics.mean(brs):.4f} | WF {auc(results['wf_y'],results['wf_p']):.4f} Brier{brier(results['wf_y'],results['wf_p']):.4f}")
print('chosen',dict(chosen))
print('inner mean AUC per config:',{k:round(float(np.mean(v)),4) for k,v in inner_all.items()})
