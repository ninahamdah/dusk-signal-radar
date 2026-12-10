import numpy as np, warnings, statistics, pickle, collections, math, re, os
warnings.filterwarnings('ignore')
exec(open('/home/hatch/workspace/goals/garapan-bounty-make-fun-via-tincan/hidden_files/token-radar-dusk/h3-breakthrough32.py').read().split("component('best+graphNN")[0])
X0,y0,Xt0=assemble(0,'blind'); print('X dim',X0.shape,flush=True)
for C in (0.02,0.025,0.03,0.04):
    component(f'ft C={C}',logit_fp(C=C))
component('ft C0.015 rel3x4 graph2',logit_fp(C=0.015,rel3w=4.0,gw=2.0))
component('ft C0.02 rel3x4 graph2',logit_fp(C=0.02,rel3w=4.0,gw=2.0))
component('ft C0.015 rel3x3 graph0',logit_fp(C=0.015,rel3w=3.0,gw=0.0))
# class weight / bagging at C0.015
def cw_fp(i,kind):
    X,y,Xte=assemble(i,kind); m=LogisticRegression(C=0.015,max_iter=1000,class_weight='balanced'); m.fit(X,y); return m.predict_proba(Xte)[:,1]
component('C0.015 classbal',cw_fp)
def bag_fp(seed=1,n=30,row=0.8,feat=0.8,C=0.015):
    def fp(i,kind):
        X,y,Xte=assemble(i,kind); rng=np.random.default_rng(seed+i*7+(0 if kind=='blind' else 100))
        ps=[]
        for b in range(n):
            ri=rng.choice(len(y),int(row*len(y)),replace=False)
            fi=rng.choice(X.shape[1],int(feat*X.shape[1]),replace=False)
            m=LogisticRegression(C=C,max_iter=1000); m.fit(X[ri][:,fi],y[ri]); ps.append(m.predict_proba(Xte[:,fi])[:,1])
        return np.mean(ps,axis=0)
    return fp
component('bag30 C0.015 r.8 f.8',bag_fp())
component('bag30 C0.015 r1 f.7',bag_fp(seed=5,row=1.0,feat=0.7))
component('bag30 C0.03 r.8 f.8',bag_fp(seed=9,C=0.03))
# squares block
def sq_fp(w=0.5,C=0.015):
    def fp(i,kind):
        X,y,Xte=assemble(i,kind)
        X2=np.hstack([X,np.clip(X,-3,3)**2*w]); Xt2=np.hstack([Xte,np.clip(Xte,-3,3)**2*w])
        m=LogisticRegression(C=C,max_iter=1000); m.fit(X2,y); return m.predict_proba(Xt2)[:,1]
    return fp
for w in (0.25,0.5):
    component(f'squares x{w}',sq_fp(w))
# Nystrom RBF block joint
from sklearn.kernel_approximation import Nystroem
def nys_fp(gamma=0.005,nc=100,w=1.0,C=0.015):
    def fp(i,kind):
        X,y,Xte=assemble(i,kind)
        ny=Nystroem(kernel='rbf',gamma=gamma,n_components=nc,random_state=3)
        A=ny.fit_transform(X); B=ny.transform(Xte)
        sc=StandardScaler(); A=sc.fit_transform(A)*w; B=sc.transform(B)*w
        m=LogisticRegression(C=C,max_iter=1000); m.fit(np.hstack([X,A]),y); return m.predict_proba(np.hstack([Xte,B]))[:,1]
    return fp
for g in (0.002,0.005,0.01):
    component(f'nystrom g{g}',nys_fp(gamma=g))
# kNN / centroid scores as extra block
def knn_block(X,y,Xte,ks=(10,30,60)):
    # cosine-ish on standardized X (already scaled blocks); use euclidean chunked
    Xn=np.linalg.norm(X,axis=1); Xtn=np.linalg.norm(Xte,axis=1)
    sim=(Xte@X.T)/np.maximum(1e-9,np.outer(Xtn,Xn))
    out=[]
    for row in sim:
        idx=np.argsort(-row)
        f=[]
        for k in ks:
            top=idx[:k]; w=np.maximum(row[top],0)**4+1e-6
            f.append(float((w*y[top]).sum()/w.sum()))
        out.append(f)
    return np.array(out)
def knn_fp(w=1.0,C=0.015):
    def fp(i,kind):
        X,y,Xte=assemble(i,kind)
        A=knn_block(X,y,X); B=knn_block(X,y,Xte)  # train self included: slight optimism in coef only
        sc=StandardScaler(); A=sc.fit_transform(A)*w; B=sc.transform(B)*w
        m=LogisticRegression(C=C,max_iter=1000); m.fit(np.hstack([X,A]),y); return m.predict_proba(np.hstack([Xte,B]))[:,1]
    return fp
component('knnblock x1',knn_fp())
def cent_fp(i,kind):
    X,y,Xte=assemble(i,kind)
    c1=X[y==1].mean(0); c0=X[y==0].mean(0)
    def sc_(Z):
        return np.column_stack([Z@c1/np.linalg.norm(c1),Z@c0/np.linalg.norm(c0),Z@(c1-c0)])
    A,B=sc_(X),sc_(Xte); s=StandardScaler(); A=s.fit_transform(A); B=s.transform(B)
    m=LogisticRegression(C=0.015,max_iter=1000); m.fit(np.hstack([X,A]),y); return m.predict_proba(np.hstack([Xte,B]))[:,1]
component('centroidblock',cent_fp)
# SVC / MLP / ET standalone for blend
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import ExtraTreesClassifier,HistGradientBoostingClassifier
def model_fp(mk):
    def fp(i,kind):
        X,y,Xte=assemble(i,kind); m=mk(); m.fit(X,y); return m.predict_proba(Xte)[:,1]
    return fp
component('svc rbf C0.1 bestX',model_fp(lambda: SVC(C=0.1,gamma='scale',probability=True,random_state=3)))
component('mlp32 a1 bestX',model_fp(lambda: MLPClassifier(hidden_layer_sizes=(32,),alpha=1.0,max_iter=500,random_state=3)))
component('et msl5 bestX',model_fp(lambda: ExtraTreesClassifier(n_estimators=400,min_samples_leaf=5,random_state=3,n_jobs=-1)))
# HistGB debug variants
component('histgb esF lr.03 it300',model_fp(lambda: HistGradientBoostingClassifier(learning_rate=0.03,max_iter=300,early_stopping=False,random_state=3)))
component('histgb esF lr.1 it100 d2',model_fp(lambda: HistGradientBoostingClassifier(learning_rate=0.1,max_iter=100,max_depth=2,early_stopping=False,random_state=3)))
# pairwise RankNet fine-tune from logit init
def ranknet_fp(lam=30.0,epochs=60,lr=0.05,C=0.015):
    def fp(i,kind):
        X,y,Xte=assemble(i,kind)
        m=LogisticRegression(C=C,max_iter=1000); m.fit(X,y)
        w=m.coef_[0].copy(); b=float(m.intercept_[0])
        rng=np.random.default_rng(11+i)
        pos=np.where(y==1)[0]; neg=np.where(y==0)[0]
        for ep in range(epochs):
            pi=rng.choice(pos,4000); ni=rng.choice(neg,4000)
            D=X[pi]-X[ni]; s=D@w
            g=1/(1+np.exp(np.clip(s,-30,30)))  # d loss/d s = -g
            grad=-(D*g[:,None]).mean(0)+lam*w/len(y)
            w-=lr*grad
        z=Xte@w+b; return 1/(1+np.exp(-np.clip(z,-30,30)))
    return fp
for lam in (10.0,30.0,100.0):
    component(f'ranknet lam{lam}',ranknet_fp(lam=lam))
pickle.dump(preds,open('/tmp/dusk33-preds.pkl','wb'))
keys=list(preds); base='ft C=0.02'
for a in keys:
    if a!=base:
        for w in (0.15,0.3):
            report(f'blend {w}*{a}+{1-w}*{base}',{a:w,base:1-w})
