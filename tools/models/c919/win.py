"""把三张照片里看到的窗角投回拟合好的机头表面，互相对照"""
from fit import *
x=np.load(R+'nose.npy'); p=x[:41]; G=surf(p,260,360,7.5)
def cam_of(k):
    n=list(OBS).index(k); q=POSE[k].copy(); dq=x[41+n*4:45+n*4]; q[5]+=dq[0]; q[6]+=dq[1]; q[2]+=dq[2]*.01; q[4]*=1+dq[3]*.01; return q
ORG={'A':(1260,320),'B':(1300,360),'C':(1150,540)}
def back(k,uv,side=1):
    q=cam_of(k); U=np.asarray(uv,float)/4+np.array(ORG[k]); X=G.reshape(-1,3); P=cam(q,X); R_=rot(q[:3]); d=((P-U)**2).sum(1); Q=np.c_[-X[:,0]-BASE,X[:,1],X[:,2]]@R_.T
    i=np.argsort(d)[:60]; i=i[d[i]<9]; 
    if not len(i): return None
    j=i[Q[i,2]>Q[i,2].max()-.35]; w=1/(d[j]+.02); return (X[j]*w[:,None]).sum(0)/w.sum()      # 朝相机那一面
PT={'S1':dict(A=(553,250),B=(548,380),C=(372,405)),'S2':dict(A=(607,175),B=(590,292),C=(463,309)),'S3':dict(A=(722,172),B=(700,292),C=(578,318)),'S4':dict(A=(785,245),B=(765,380),C=(608,436)),'S5':dict(A=(660,261),B=(635,388),C=(447,448)),
    'F1':dict(A=(752,177),B=(730,290),C=(617,318)),'F2':dict(A=(828,247),B=(805,383),C=(655,452)),'F3':dict(A=(980,275),B=(925,386),C=(848,475)),'F4':dict(A=(868,192),B=(845,302),C=(800,350))}
if __name__=='__main__':
    for n,o in PT.items():
        r={k:back(k,v) for k,v in o.items()}; print(n,{k:(v.round(2).tolist() if v is not None else None) for k,v in r.items()})
