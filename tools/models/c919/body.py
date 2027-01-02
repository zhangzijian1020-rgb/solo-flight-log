"""C919 整个机身蒙皮：机头 = 三张真机照片平差（ba.py），等直段 = 3.96 米圆筒，机尾 = 中国商飞手册侧视图量出来的上下轮廓。
贴图：舷窗、舱门、应急出口、货舱门、舱口盖、探头、雷达罩接缝，位置同样来自照片和手册侧视图。"""
import sys; sys.path.insert(0,'/home/claude/acx2/c919'); sys.path.insert(0,'/home/claude/acx2')
from fit import *
import ba
_x=np.load(R+'ba.npy'); _p,_C,_PX=ba.split(_x); PP=dict(zip(ba.NM,_PX)); DN=6.75; LEN=38.90; YM=.761; XN=19.869
AT,AB,AW,AE=1.989,-2.211,1.989,2.06           # 接 A320 翼身整流罩的那段圆筒
_S=31.74; _D=lambda x:38.90-(885.5-x)/_S; _Y=lambda y:1.98-(y-342)/_S
TOP=np.array([(24.,AT),(29.9,1.975),(_D(680),_Y(345)),(_D(720),_Y(348)),(_D(760),_Y(350.6)),(_D(800),_Y(352.8)),(_D(840),_Y(357.5)),(_D(862),_Y(361.8)),(38.90,_Y(366.5))])
BOT=np.array([(22.,AB),(_D(440),-2.19),(_D(480),_Y(472.7)),(_D(520),_Y(469)),(_D(560),_Y(464)),(_D(600),_Y(457)),(_D(640),_Y(449)),(_D(680),_Y(440)),(_D(720),_Y(430)),(_D(760),_Y(420)),(_D(800),_Y(408)),(_D(840),_Y(395.5)),(38.90,_Y(382.5))])
HW=np.array([(24.,AW),(26,1.985),(27,1.965),(28,1.925),(29,1.86),(30,1.775),(31,1.67),(32,1.545),(33,1.405),(34,1.25),(35,1.085),(36,.905),(37,.70),(38,.465),(38.9,.262)])
_pt,_pb,_pw=PC(*TOP.T),PC(*BOT.T),PC(*HW.T)
def S(d):
    d=np.atleast_1d(np.asarray(d,float)); a=np.array(sect(_p,np.minimum(d,L0))); k=np.clip((d-4.6)/(6.7-4.6),0,1); k=k*k*(3-2*k); t=np.array([np.full(len(d),v) for v in (AT,AB,AW,0.,2.,AE)]); o=a*(1-k)+t*k
    m=d>24; 
    if m.any():
        q=d[m]; yt,yb=_pt(q),_pb(q); u=np.clip((q-24)/8,0,1); o[:,m]=np.array([yt,yb,_pw(q),(yt+yb)/2*u,np.full(len(q),2.),AE+(2.-AE)*u])
    return o
def at(d,th):
    d,th=np.broadcast_arrays(np.asarray(d,float),np.asarray(th,float)); sh=d.shape; d=d.ravel(); th=th.ravel(); yt,yb,w,ym,eu,el=S(d); c,s=np.cos(th),np.sin(th); u=c>=0; n=np.where(u,eu,el); z=np.sign(s)*np.abs(s)**(2/n)*w; y=np.where(u,np.abs(c)**(2/n)*(yt-ym),-np.abs(c)**(2/n)*(ym-yb))+ym; return np.stack([d,y,z],-1).reshape(*sh,3)
def th_y(d,y,side=1):
    """侧面上 (d, y) → 参数角"""
    d,y=np.broadcast_arrays(np.atleast_1d(np.asarray(d,float)),np.atleast_1d(np.asarray(y,float))); yt,yb,w,ym,eu,el=S(d); u=y>=ym; n=np.where(u,eu,el); h=np.where(u,yt-ym,ym-yb); c=np.clip(np.abs(y-ym)/h,0,1)**(n/2); t=np.arccos(c); t=np.where(u,t,np.pi-t); return t if side>0 else 2*np.pi-t
def rho(P):
    """点相对蒙皮的位置：<0 在里面，>0 在外面（米，近似）"""
    yt,yb,w,ym,eu,el=S(np.clip(P[:,0],1e-4,LEN)); u=P[:,1]>=ym; n=np.where(u,eu,el); h=np.where(u,yt-ym,ym-yb); r=((np.abs(P[:,2])/w)**n+(np.abs(P[:,1]-ym)/h)**n)**(1/n); return (r-1)*np.hypot(P[:,2],P[:,1]-ym)
def grid(d,na=96):
    th=np.linspace(0,2*np.pi,na+1); return at(d[:,None],th[None,:]),th
def quads(G,u,v,part,flip=False):
    T=[];U=[]
    for i in range(G.shape[0]-1):
        for j in range(G.shape[1]-1):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            for t in ((0,1,2),(0,2,3)): T.append([G[q[k]] for k in t]); U.append([(u[q[k][0]],v[q[k][1]]) for k in t])
    return np.array(T),np.array(U)
def skin():
    """返回 [(三角形(d,y,z), UV, 部件, 贴图名)]"""
    s=np.linspace(0,1,64); d=DN*(.02*s+.98*s**2.1); d[0]=.0004; d[-1]=DN; G,th=grid(d); A=quads(G,d/DN,1-th/(2*np.pi),'BODY')
    d2=np.r_[np.linspace(DN,24,24),np.linspace(24.6,38.0,34)]; G2,_=grid(d2); B=quads(G2,(d2-DN)/(LEN-DN),1-th/(2*np.pi),'BODY')
    d3=np.r_[38.0,38.3,38.6,38.88,38.90]; G3,_=grid(d3); C=quads(G3,d3*0,th*0,'METAL'); e=G3[-1]; ce=e.mean(0); inn=ce+(e-ce)*.86; ri=np.stack([e,inn]); I1=quads(ri,np.zeros(2),th*0,'METAL'); back=inn+np.array([-.22,0,0]); c2=back.mean(0); I2=quads(np.stack([inn,back]),np.zeros(2),th*0,'DARK'); I3=(np.array([[back[j],back[j+1],c2] for j in range(len(th)-1)]),np.zeros((len(th)-1,3,2)))
    return [(A,'BODY','c919n'),(B,'BODY','c919'),(C,'METAL',None),(I1,'METAL',None),(I2,'DARK',None),(I3,'DARK',None)]
def tube(path,r=.012,lift=.02,n=6):
    """贴着蒙皮走的细杆（雨刷）"""
    P=np.array(path); N=np.array([0.,0,0]); T=[]
    for a,b in zip(P[:-1],P[1:]):
        t=(b-a)/np.linalg.norm(b-a); u=np.cross(t,[0,1,0]); u/=np.linalg.norm(u); v=np.cross(t,u); R0=[a+r*(np.cos(q)*u+np.sin(q)*v) for q in np.linspace(0,2*np.pi,n+1)]; R1=[x+b-a for x in R0]
        for j in range(n): T+= [[R0[j],R1[j],R1[j+1]],[R0[j],R1[j+1],R0[j+1]]]
    return np.array(T)
def wipers():
    """停在中间立柱两旁的两根雨刷（照片 C）：从风挡下沿的转轴往上"""
    T=[]
    for sd in (1,-1):
        a=at(1.02,th_y(1.02,.18,1))  # 占位
        b0,b1=np.array([.93,.19,sd*.30]),np.array([1.03,.27,sd*.13]); tp=np.array([1.60,.80,sd*.085]); mid=.5*(b1+tp)
        o=np.array([-.03,.035,0]); arm=[b0+o,b1+o,mid+o*1.4]; bl=[b1+(tp-b1)*.02+o*.9,tp+o*.9]; T.append(tube(arm,.014)); T.append(tube(bl,.011))
    return np.concatenate(T)
WINF=[6.48+.5305*i for i in range(16)]; WINR=[17.41+.5277*i for i in range(23)]; EXIT=[15.48,16.60]; WY=.43
def rr(d0,d1,y0,y1,r,n=8):
    """圆角矩形（侧视图里的米），返回多边形点"""
    P=[]
    for cx,cy,a0 in ((d1-r,y1-r,0),(d0+r,y1-r,90),(d0+r,y0+r,180),(d1-r,y0+r,270)):
        for a in np.radians(np.linspace(a0,a0+90,n)): P.append((cx+r*np.cos(a),cy+r*np.sin(a)))
    return np.array(P)
def textures(out):
    from PIL import ImageDraw,ImageFilter
    SS=2
    def sheet(W,H,d0,d1,name,fn):
        im=Image.new('L',(W*SS,H*SS),255); dr=ImageDraw.Draw(im); ppm=W*SS/(d1-d0)
        def uv(P,side):      # (d,y) → 像素
            P=np.asarray(P,float); t=th_y(P[:,0],P[:,1],side)/(2*np.pi); return np.c_[(P[:,0]-d0)/(d1-d0)*W*SS,t*H*SS]
        def dens(P,n=6): Q=np.r_[P,P[:1]]; return np.concatenate([a+(b-a)*np.linspace(0,1,n,endpoint=False)[:,None] for a,b in zip(Q[:-1],Q[1:])])
        def line(P,w,c,closed=True,sides=(1,-1)):
            for s in sides: q=uv(dens(np.asarray(P,float)) if closed else np.concatenate([a+(b-a)*np.linspace(0,1,12)[:,None] for a,b in zip(np.asarray(P,float)[:-1],np.asarray(P,float)[1:])]),s); dr.line([tuple(v) for v in (np.r_[q,q[:1]] if closed else q)],fill=c,width=max(1,int(round(w*ppm))),joint='curve')
        def fill(P,c,sides=(1,-1)):
            for s in sides: dr.polygon([tuple(v) for v in uv(dens(np.asarray(P,float)),s)],fill=c)
        def ring(d,w,c,y0=-9,y1=9):
            th=np.linspace(0,2*np.pi,400); x=(d-d0)/(d1-d0)*W*SS; dr.line([(x,t/(2*np.pi)*H*SS) for t in th],fill=c,width=max(1,int(round(w*ppm))))
        fn(dr,line,fill,ring,uv,ppm,lambda d:(d-d0)/(d1-d0)*W*SS,H*SS); im=im.resize((W,H),Image.LANCZOS); return im
    def window(line,fill,d,sides=(1,-1)):
        fill(rr(d-.150,d+.150,WY-.215,WY+.215,.125),214,sides); fill(rr(d-.125,d+.125,WY-.185,WY+.185,.105),96,sides); fill(rr(d-.112,d+.112,WY-.172,WY+.172,.095),58,sides)
    def door(line,fill,c,w,y0,y1,r,win,sides):
        line(rr(c-w/2,c+w/2,y0,y1,r),.022,92,True,sides); fill(rr(c+win[0]-.055,c+win[0]+.055,win[1]-.14,win[1]+.14,.05),70,sides); fill(rr(c-w/2-.02,c+w/2+.02,y0-.075,y0-.028,.02),150,sides); fill(rr(c-win[0]*.3-.10,c-win[0]*.3+.02,win[1]-.02,win[1]+.02,.015),150,sides)
    def body(dr,line,fill,ring,uv,ppm,X,HH):
        for d in np.arange(8.1,37.5,2.665): ring(d,.008,232)
        for d in (30.2,36.6): ring(d,.010,214)
        for y in (-.62,1.25): line([(DN+.01,y),(24,y),(30,y if y>0 else y+.35)],.007,236,False)
        for d in WINF+WINR:
            if d>DN+.2: window(line,fill,d)
        for e in EXIT: line(rr(e-.30,e+.30,-.22,.92,.10),.020,96); window(line,fill,e); fill(rr(e-.05,e+.05,-.12,-.09,.01),120)
        door(line,fill,31.02,.90,-.50,1.35,.11,(.20,.47),(1,-1))
        line(rr(9.05,10.95,-1.72,-.62,.06),.012,150,True,(1,)); line(rr(25.2,27.0,-1.55,-.55,.06),.012,150,True,(1,)); line(rr(27.9,28.8,-1.15,-.45,.05),.010,165,True,(1,))       # 货舱门（右侧）
        line([(33.2,-.9),(38,.2)],.007,225,False)
    def nose(dr,line,fill,ring,uv,ppm,X,HH):
        yj=np.array([.09,-.09,-.18,-.29,-.42,-.70,-.97,-1.24,-1.40,-1.52]); dj=np.array([.70,.73,.77,.81,.865,.91,.94,.95,.90,.87]); f=lambda y:np.interp(y,yj[::-1],dj[::-1]); j=[]
        for s in (1,-1):        # 雷达罩接缝
            d_=np.linspace(.60,1.0,400); th=np.linspace(0,np.pi,160); pts=[]
            for t in th:
                Q=at(d_,np.full(400,t)); g=Q[:,0]-f(Q[:,1]); i=int(np.argmin(np.abs(g))); tt=t if s>0 else 2*np.pi-t; pts.append((X(Q[i,0]),tt/(2*np.pi)*HH))
            dr.line(pts,fill=128,width=int(round(.014*ppm)))
        for a in (.10,.34,.66,.90):          # 避雷条
            for s in (1,-1):
                t=a*np.pi; tt=t if s>0 else 2*np.pi-t; dr.line([(X(.86),tt/(2*np.pi)*HH),(X(.16),tt/(2*np.pi)*HH)],fill=196,width=int(round(.014*ppm)))
        D_=[PP[k] for k in ('D1','D2','D3','D4')]; c=np.mean([q[0] for q in D_]); door(line,fill,c,.90,-.48,1.41,.12,(PP['DW'][0]-c,PP['DW'][1]),(1,-1))
        H=np.array([PP[k][:2] for k in ('H1','H2','H3','H4')]); Q=[]           # 右上方的逃生舱口：四角倒圆
        for i in range(4):
            a,b,c_=H[i-1],H[i],H[(i+1)%4]; u=(a-b)/np.linalg.norm(a-b); v=(c_-b)/np.linalg.norm(c_-b); r_=.10
            for t in np.linspace(0,1,8): Q.append((1-t)**2*(b+u*r_)+2*t*(1-t)*b+t*t*(b+v*r_))
        line(Q,.020,138,True,(1,))
        for k,r in (('P1',.030),('P2',.038),('P3',.038),('P4',.026),('P5',.036)):
            q=PP[k]; fill(rr(q[0]-r*1.5,q[0]+r*1.5,q[1]-r*1.5,q[1]+r*1.5,r*1.4),205); fill(rr(q[0]-r,q[0]+r,q[1]-r,q[1]+r,r*.95),84)
        q=PP['G1']; fill(rr(q[0]-.08,q[0]+.08,q[1]-.08,q[1]+.08,.079),206)
        ring(6.05,.008,232); ring(3.75,.008,236); line([(1.0,-.62),(DN-.01,-.62)],.007,236,False)
        for s in (1,-1): line([(4.35,-2.04),(6.35,-2.08)],.012,150,False,(s,)); line([(3.35,-1.98),(4.35,-2.02)],.012,160,False,(s,))
        line(rr(3.05,4.35,-1.62,-1.24,.10),.010,178)
        window(line,fill,WINF[0])
    a=sheet(4096,2048,DN,LEN,'c919',body); b=sheet(2048,2048,0,DN,'c919n',nose)
    def nz(im,k,seed):      # 一点点脏污，免得像塑料
        g=np.random.default_rng(seed).random((im.height//16,im.width//16)); g=np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize(im.size,Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))).astype(float); q=np.asarray(im).astype(float); return Image.fromarray(np.clip(q-np.abs(g-128)/128*k,0,255).astype(np.uint8))
    a=nz(a,5,3).convert('RGB'); b=nz(b,5,4).convert('RGB'); a.save(out+'c919.webp',quality=90,method=6); a.resize((2048,1024),Image.LANCZOS).save(out+'c919_2k.webp',quality=90,method=6); b.save(out+'c919n.webp',quality=90,method=6)
    import os; print('贴图 KB',[os.path.getsize(out+n)//1024 for n in ('c919.webp','c919_2k.webp','c919n.webp')]); return a,b
if __name__=='__main__':
    a,b=textures('/home/claude/acx2/tex/'); W=Image.new('RGB',(2000,1500)); W.paste(a.resize((2000,1000)),(0,0)); W.paste(b.resize((500,500)),(0,1000)); W.paste(b.crop((0,0,1100,1100)).resize((500,500)),(520,1000)); W.save('/tmp/c9tex.jpg',quality=88); d=np.array([24,26,28,30,32,34,36,38,38.9]); print(S(d).round(2).tolist()[:3])
