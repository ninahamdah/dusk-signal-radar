import numpy as np, warnings, statistics, pickle, collections, math, re, os
warnings.filterwarnings('ignore')
exec(open('/home/hatch/workspace/goals/garapan-bounty-make-fun-via-tincan/hidden_files/token-radar-dusk/h3-breakthrough33.py').read().split("for C in (0.02")[0])
from sklearn.svm import SVC
from sklearn.kernel_ridge import KernelRidge
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis,QuadraticDiscriminantAnalysis
def model_fp(mk,scale_out=False):
    def fp(i,kind):
        X,y,Xte=assemble(i,kind); m=mk(); m.fit(X,y)
        if hasattr(m,'predict_proba'): return m.predict_proba(Xte)[:,1]
        z=m.predict(Xte); return 1/(1+np.exp(-np.clip(z,-30,30)))
    return fp
component('logit C0.015',logit_fp(C=0.015))
for C in (0.05,0.2,0.5):
    component(f'svc rbf C{C}',model_fp(lambda C=C: SVC(C=C,gamma='scale',probability=True,random_state=3)))
for g in (0.002,0.01):
    component(f'svc rbf C0.1 g{g}',model_fp(lambda g=g: SVC(C=0.1,gamma=g,probability=True,random_state=3)))
component('svc poly2 C0.1',model_fp(lambda: SVC(C=0.1,kernel='poly',degree=2,gamma='scale',coef0=1,probability=True,random_state=3)))
component('krr rbf a1 g.005',model_fp(lambda: KernelRidge(kernel='rbf',alpha=1.0,gamma=0.005)))
component('krr rbf a10 g.002',model_fp(lambda: KernelRidge(kernel='rbf',alpha=10.0,gamma=0.002)))
component('lda shrink',model_fp(lambda: LinearDiscriminantAnalysis(solver='lsqr',shrinkage='auto')))
component('qda reg0.5',model_fp(lambda: QuadraticDiscriminantAnalysis(reg_param=0.5)))
component('nystrom g0.005',nys_fp(gamma=0.005))
component('nystrom g0.01 nc200',nys_fp(gamma=0.01,nc=200))
component('nystrom g0.005 w2',nys_fp(gamma=0.005,w=2.0))
component('ranknet lam100',ranknet_fp(lam=100.0))
component('knnblock',knn_fp())
component('bag30',bag_fp(seed=5,row=1.0,feat=0.7))
pickle.dump(preds,open('/tmp/dusk34-preds.pkl','wb'))
# preset ensembles (declared exploratory selection on A)
def ens(name,weights):
    tot=sum(weights.values()); report(name,{k:v/tot for k,v in weights.items()})
ens('ens logit+svc.15',{'logit C0.015':0.85,'svc rbf C0.1 g0.002':0.15})
for sk in [k for k in preds if k.startswith('svc') or k.startswith('krr')]:
    ens(f'ens logit85+{sk}15',{'logit C0.015':0.85,sk:0.15})
    ens(f'ens nys85+{sk}15',{'nystrom g0.005':0.85,sk:0.15})
ens('ens logit70 nys15 svc15',{'logit C0.015':0.7,'nystrom g0.005':0.15,'svc rbf C0.1 g0.002':0.15})
ens('ens logit60 nys15 svc15 knn10',{'logit C0.015':0.6,'nystrom g0.005':0.15,'svc rbf C0.1 g0.002':0.15,'knnblock':0.1})
ens('ens equal logit nys rank svc knn bag',{'logit C0.015':1,'nystrom g0.005':1,'ranknet lam100':1,'svc rbf C0.1 g0.002':1,'knnblock':1,'bag30':1})
ens('ens logit50 nys20 rank15 svc15',{'logit C0.015':0.5,'nystrom g0.005':0.2,'ranknet lam100':0.15,'svc rbf C0.1 g0.002':0.15})
ens('ens logit40 nys30 svc30',{'logit C0.015':0.4,'nystrom g0.005':0.3,'svc rbf C0.1 g0.002':0.3})
