"""三张照片联合平差：机头外形 + 相机 + 窗角、舱门、舱口盖、探头的三维位置一起解"""
from fit import *
import json
ORG={'A':(1260,320),'B':(1300,360),'C':(1150,540)}; KS=['A','B','C']
PT={'S1':dict(A=(553,250),B=(548,380),C=(372,405)),'S2':dict(A=(607,175),B=(590,292),C=(463,309)),'S3':dict(A=(722,172),B=(700,292),C=(578,318)),'S4':dict(A=(785,245),B=(765,380),C=(608,436)),'S5':dict(A=(660,261),B=(635,388),C=(447,448)),
    'F1':dict(A=(752,177),B=(730,290),C=(617,318)),'F2':dict(A=(828,247),B=(805,383),C=(655,452)),'F3':dict(A=(980,275),B=(925,386),C=(848,475)),'F4':dict(C=(800,350),A=(873,196)),
    'D1':dict(A=(180,142),B=(171,201),C=(160,90)),'D2':dict(A=(325,128),B=(315,206),C=(264,122)),'D3':dict(A=(289,416),B=(290,512),C=(154,497)),'D4':dict(A=(146,436),B=(142,512),C=(60,468)),'DW':dict(A=(182,259),B=(182,340),C=(98,278)),
    'H1':dict(A=(547,118),B=(530,215),C=(452,187)),'H2':dict(A=(580,98),B=(548,180),C=(524,132)),'H3':dict(A=(672,115),B=(640,200),C=(598,180)),'H4':dict(A=(625,135),B=(610,238),C=(513,232)),
    'P1':dict(A=(692,296),B=(677,435),C=(487,507)),'P2':dict(A=(728,350),B=(711,492),C=(509,583)),'P3':dict(A=(728,398),B=(711,541),C=(509,642)),'P4':dict(A=(690,463),B=(671,600),C=(478,701)),'P5':dict(A=(744,497),B=(721,631),C=(533,746)),'G1':dict(A=(789,296),C=(580,522))}
DR={'S1':(1.68,.25),'S2':(1.345,.855),'S3':(.89,.90),'S4':(1.01,.31),'S5':(1.50,.15),'F1':(.84,.90),'F2':(.92,.25),'F4':(.14,.86),'F3':(.20,.21)}   # 中国商飞正视图量得的 (z, y)，线条粗，误差约 5 厘米
NM=list(PT); WP={'F3':.4,'F4':.4}
i0=41; nc=18; ip=i0+nc
def split(x): return x[:41],x[i0:ip].reshape(3,6),x[ip:].reshape(-1,3)
def camk(k,c):
    q=POSE[k].copy(); q[:3]+=c[:3]*.01; q[4]*=1+c[3]*.01; q[5]+=c[4]; q[6]+=c[5]; return q
def off(p,P):
    yt,yb,w,ym,eu,el=sect(p,np.maximum(P[:,0],1e-4)); u=P[:,1]>=ym; n=np.where(u,eu,el); h=np.where(u,yt-ym,ym-yb); r=((np.abs(P[:,2])/np.maximum(w,1e-3)+1e-9)**n+(np.abs(P[:,1]-ym)/np.maximum(h,1e-3)+1e-9)**n)**(1/n); return (r-1)*np.hypot(P[:,2],P[:,1]-ym)
def res2(x,full=False):
    p,C,P=split(x); X=surf(p).reshape(-1,3); sil=[]; rp=[]
    for j,k in enumerate(KS):
        q=camk(k,C[j]); Q=OBS[k][0]; U=cam(q,X); N=NRM[k]; T=np.c_[-N[:,1],N[:,0]]; a=U@N.T-(Q*N).sum(1); t=U@T.T-(Q*T).sum(1); sil.append(np.where(np.abs(t)<14,a,-1e3).max(0))
        ix=[i for i,n in enumerate(NM) if k in PT[n]]; uv=np.array([PT[NM[i]][k] for i in ix],float)/4+np.array(ORG[k]); rp.append(((cam(q,P[ix])-uv)*np.array([WP.get(NM[i],1.) for i in ix])[:,None]).ravel())
    so=off(p,P); dr=np.array([[P[NM.index(n)][2]-v[0],P[NM.index(n)][1]-v[1]] for n,v in DR.items()])
    if full: return sil,rp,so,dr
    g=lambda f,k_:np.diff(f(np.linspace(.12,1,24)),3)*k_; y0,a,b,c,m,eu,el=unpack(p)
    reg=np.r_[g(a,60),g(b,60),g(c,60),np.diff(np.r_[p[33:37],2.])*.8,np.diff(np.r_[p[37:41],2.])*.8,(p[33:41]-2)*np.array([2.5,2.,.5,.25,2.5,2.,.5,.25]),(p[31:33]-np.array([.75,.35]))*1.,(C*np.array([1.,1.,1.,1.,.12,.12])).ravel(),(y0+.85)*12]
    return np.r_[np.concatenate(sil)*1.2,np.concatenate(rp),so*60,dr.ravel()*12,reg]
if __name__=='__main__':
    x1=np.load(R+'nose.npy'); import win
    P0=[]; 
    for n in NM:
        v=[win.back(k,uv) for k,uv in PT[n].items()]; v=[q for q in v if q is not None]; P0.append(np.mean(v,0) if v else [1.1,.25,.2])
    C0=np.zeros((3,6)); 
    for j in range(3): dq=x1[41+j*4:45+j*4]; C0[j]=[0,0,dq[2],dq[3],dq[0],dq[1]]
    x0=np.r_[x1[:41],C0.ravel(),np.array(P0).ravel()]
    s=least_squares(res2,x0,x_scale=np.r_[.1,np.full(30,.03),.2,.2,np.full(8,.2),np.tile([1,1,1,.5,2,2],3),np.full(3*len(NM),.1)],max_nfev=60); np.save(R+'ba.npy',s.x); sil,rp,so,dr=res2(s.x,True); p,C,P=split(s.x)
    for j,k in enumerate(KS): print(k,'轮廓 %.2f/%.1f'%(np.sqrt((sil[j]**2).mean()),np.abs(sil[j]).max()),'特征点 %.2f/%.1f'%(np.sqrt((rp[j]**2).mean()),np.abs(rp[j]).max()),'相机',C[j].round(2).tolist())
    print('离表面(厘米)',(so*100).round(1).tolist()); print('和厂家正视图相差(厘米)',{n:(d*100).round(0).tolist() for n,d in zip(DR,dr)})
    for n,q in zip(NM,P): print(n,q.round(3).tolist(),end=' ')
    d=np.array([0,.1,.3,.6,1,1.5,2,2.5,3,3.5,4,5,6,7.2]); Y=sect(p,d); print('\nd  ',d.tolist()); [print(n,v.round(2).tolist()) for n,v in zip(('顶 ','底 ','半宽','最宽处','上指数','下指数'),Y)]
