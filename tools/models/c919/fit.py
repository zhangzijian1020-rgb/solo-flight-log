"""C919 机头外形：三张真机照片的轮廓一起拟合"""
import sys; sys.path.insert(0,'/home/claude/acx2/c919'); from pose import *
from scipy.interpolate import PchipInterpolator as PC
from PIL import Image
R='/home/claude/acx2/c919/'; L0=7.2; YT,YB,W0=1.98,-2.18,1.98
def sky(a): r,g,b=[a[...,i].astype(float) for i in range(3)]; return (b>r+22)&(b>g+4)&(b>115)
def outlineA():
    m=~sky(np.asarray(Image.open('/home/claude/ref/photos/c919_34.jpg').convert('RGB'))); P=[]
    for x in list(range(10,885,35)): i=np.where(m[40:700,x])[0]; P.append((x,40+i[0],0))
    for y in range(330,560,22): i=np.where(m[y,900:1239])[0]; P.append((900+i[-1]+1,y,1))
    for x in list(range(500,1120,35))+[20,60,100,140,180]: i=np.where(m[300:,x])[0]; P.append((x,300+i[-1]+1,2))
    return np.array(P,float)
B_=[(0,108),(100,107),(200,110),(300,113),(400,120),(470,129),(540,142),(600,157),(660,178),(720,207),(780,243),(820,272),(845,298),(870,322),(900,352),(935,386),(965,403),(1000,432),(1035,470),(1065,508),(1088,545),(1100,580),(1094,613),(1075,640),(1045,663),(1000,687),(940,707),(860,728),(780,745),(700,758),(620,768),(540,776),(450,783)]
C_=[(585,0),(640,26),(700,70),(760,117),(820,172),(858,215),(886,256),(910,290),(935,330),(960,372),(985,420),(1003,465),(1022,515),(1038,565),(1048,620),(1051,670),(1045,720),(1027,772),(995,818),(945,848),(880,860),(800,859),(720,851),(640,838),(560,815)]
def normals(Q,closed=False):
    """沿轮廓顺时针（图像坐标，先上边往右，再绕过机头往下往左）：外法线"""
    t=np.gradient(Q,axis=0); n=np.c_[t[:,1],-t[:,0]]; return n/np.linalg.norm(n,axis=1,keepdims=True)
A=outlineA(); top=A[A[:,2]==0][:,:2]; fr=A[A[:,2]==1][:,:2]; bo=A[A[:,2]==2][:,:2]; bo=bo[np.argsort(-bo[:,0])]; rear=bo[bo[:,0]<200]; bo=bo[bo[:,0]>=480]
fr=fr[fr[:,0]>1060]; QA=np.r_[top,fr,bo]
css=lambda Q,o:np.asarray(Q,float)/4+np.array(o)
OBS={'A':(css(QA,(1260,320)),'poseA.npy'),'B':(css(B_,(1300,360)),'poseB.npy'),'C':(css(C_,(1150,540)),'poseC.npy')}
K=np.array([0,.09,.18,.28,.38,.48,.58,.68,.78,.89,1.]); KM=np.array([0,.3,.6,1.]); KE=np.array([0,.3,.5,.7,1.])
def unpack(p):
    y0=p[0]; a=np.r_[0,np.cumsum(np.abs(p[1:11]))]; a=a/a[-1]; b=np.r_[0,np.cumsum(np.abs(p[11:21]))]; b=b/b[-1]; c=np.r_[0,np.cumsum(np.abs(p[21:31]))]; c=c/c[-1]; m=np.r_[1,p[31:33],0]; eu=np.r_[p[33:37],2.]; el=np.r_[p[37:41],2.]; return y0,PC(K,a),PC(K,b),PC(K,c),PC(KM,m),PC(KE,eu),PC(KE,el)
def sect(p,d):
    y0,a,b,c,m,eu,el=unpack(p); t=np.sqrt(np.clip(d,0,L0)/L0); yt=y0+(YT-y0)*a(t); yb=y0+(YB-y0)*b(t); w=W0*c(t); ym=yb+(yt-yb)*np.clip((m(t)*y0-yb)/np.maximum(yt-yb,1e-6),.15,.85); return yt,yb,w,ym,eu(t),el(t)
def surf(p,nd=64,na=72,dmax=9.5):
    s=np.linspace(0,1,nd)**1.0; d=s*s*dmax; yt,yb,w,ym,eu,el=sect(p,d); th=np.linspace(0,2*np.pi,na,endpoint=False); c,sn=np.cos(th),np.sin(th); X=np.zeros((nd,na,3)); X[...,0]=d[:,None]
    pu=2/eu[:,None]; pl=2/el[:,None]; up=c>=0; 
    z=np.where(up[None],np.sign(sn)*np.abs(sn)**pu,np.sign(sn)*np.abs(sn)**pl)*w[:,None]; y=np.where(up[None],np.abs(c)**pu*(yt-ym)[:,None],-np.abs(c)**pl*(ym-yb)[:,None])+ym[:,None]
    X[...,1]=y; X[...,2]=z; return X
def resid(x,full=False):
    p=x[:41]; X=surf(p).reshape(-1,3); out=[]
    for n,(k,(Q,f)) in enumerate(OBS.items()):
        q=POSE[k].copy(); dq=x[41+n*4:45+n*4]; q[5]+=dq[0]; q[6]+=dq[1]; q[2]+=dq[2]*.01; q[4]*=1+dq[3]*.01
        U=cam(q,X); N=NRM[k]; T=np.c_[-N[:,1],N[:,0]]; a=U@N.T-(Q*N).sum(1); t=U@T.T-(Q*T).sum(1); a=np.where(np.abs(t)<14,a,-1e3); out.append(a.max(0))
    e=np.concatenate(out); reg=[]
    g=lambda f,k_:np.diff(f(np.linspace(.12,1,24)),3)*k_
    y0,a,b,c,m,eu,el=unpack(p); reg=np.r_[g(a,60),g(b,60),g(c,60),np.diff(np.r_[p[33:37],2.])*.8,np.diff(np.r_[p[37:41],2.])*.8,(p[33:41]-2)*np.array([2.5,2.,.5,.25,2.5,2.,.5,.25]),(p[31:33]-np.array([.75,.35]))*1.,x[41:]*np.tile([.25,.25,.6,1.2],3),(y0+.80)*12]
    return (e,out) if full else np.r_[e,reg]
POSE={k:np.load(R+f) for k,(Q,f) in OBS.items()}; NRM={k:normals(Q) for k,(Q,f) in OBS.items()}
if __name__=='__main__':
    inc=np.diff(np.sqrt(np.sin(np.minimum(K,1)*np.pi/2)) if False else np.sin(K*np.pi/2)); p0=np.r_[-.8,inc,inc,inc,.75,.35,[2]*8]; x0=np.r_[p0,np.zeros(12)]
    s=least_squares(resid,x0,x_scale=np.r_[.1,np.full(30,.03),.2,.2,np.full(8,.2),np.tile([1,1,.5,.5],3)],max_nfev=120,verbose=0); x=s.x; e,o=resid(x,True); np.save(R+'nose.npy',x)
    for k,v in zip(OBS,o): print(k,'轮廓误差 像素(1像素≈2.4厘米) 均方 %.2f 最大 %.1f'%(np.sqrt((v**2).mean()),np.abs(v).max()),v.round(1).tolist())
    print('相机微调',x[41:].round(2).tolist()); d=np.array([0,.1,.3,.6,1,1.5,2,2.5,3,3.5,4,5,6,7.2]); Y=sect(x[:41],d); print('d  ',d.tolist()); [print(n,v.round(2).tolist()) for n,v in zip(('顶 ','底 ','半宽','最宽处','上指数','下指数'),Y)]
