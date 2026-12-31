"""座位视角用的两张大图：a = 整面墙的底图（3×2 格），b = 中间那扇窗的高清图（4×4 格）。每一格是一种光的灰度，开了 2.2 次方存。"""
import numpy as np, os, sys, math
from PIL import Image, ImageDraw, ImageFilter
O='/home/claude/bl/out/'; D='/home/claude/stand_src/override/cabin/'; os.makedirs(D,exist_ok=True)
kind=sys.argv[1]; P={'std':('S_',.22,.28,.1165,.1590),'b787':('B_',.24,.35,.1360,.2335)}[kind]; pre,BX,BZ,GA,GB=P; EX,EZ=.72,.54; NE=2.9 if kind=='std' else 3.0
MX={'c':.7,'s':.40,'l':7.5,'h':7.5}
def L(n):          # PLACE：还没算好的先用小图顶一下
    f=O+pre+n+'.npy'
    if os.path.exists(f): return np.load(f).astype(np.float32)
    k,o,z=n[0],n[1],n[3]; print('placeholder',n); a=np.load(O+('t_%s.npy'%k)).astype(np.float32); h,w=a.shape[:2]
    if z=='c': a=a[round(h*(.5-BZ/EZ/2)):round(h*(.5+BZ/EZ/2)),round(w*(.5-BX/EX/2)):round(w*(.5+BX/EX/2))]
    return a
g=lambda a:a[...,:3]@np.array([.30,.59,.11],np.float32)
enc=lambda v,k:np.clip(v/MX[k],0,1)**(1/2.2)
rs=lambda a,w,h,f=Image.LANCZOS:np.asarray(Image.fromarray(a.astype(np.float32),mode='F').resize((w,h),f))
rng=np.random.default_rng(5); q8=lambda a:np.clip(a*255+rng.uniform(-.5,.5,a.shape),0,255).astype(np.uint8)
def lipmask(w,h,d):
    im=Image.new('L',(w*3,h*3),0); a=GA+.0121+d; b=GB+.0151+d; pts=[]
    for i in range(300):
        t=2*math.pi*i/300; c,s=math.cos(t),math.sin(t); x=a*math.copysign(abs(c)**(2/NE),c); z=b*math.copysign(abs(s)**(2/NE),s); y=.0586-(1.75-math.sqrt(1.75**2-z*z))*.45; k=.62/(.62+y); pts.append(((x*k/BX+1)/2*w*3,(1-(z*k/BZ+1)/2)*h*3))
    ImageDraw.Draw(im).polygon(pts,fill=255); return np.asarray(im.resize((w,h),Image.LANCZOS)).astype(np.float32)/255
def gb(a,r):        # 三次盒式模糊 ≈ 高斯模糊
    a=a.astype(np.float64); n=max(1,int(r*1.0))
    for ax in (0,1):
        for _ in range(3):
            p=np.concatenate([np.repeat(np.take(a,[0],ax),n+1,ax),a,np.repeat(np.take(a,[-1],ax),n,ax)],ax); c=np.cumsum(p,ax); k=2*n+1; sl=lambda i,j:tuple(slice(i,j) if q==ax else slice(None) for q in range(a.ndim)); a=(c[sl(k,None)]-c[sl(0,-k)])/k
    return a.astype(np.float32)
def fill(v,m):
    bl=gb; o=v*m; done=m.copy()
    for r in (4,9,20,42,90,180): w=bl(m,r); q=bl(v*m,r)/np.maximum(w,1e-5); t=np.clip(w*40,0,1)*(1-done); o=o+q*t; done=done+t
    return o
tw,th=1080,810; A=np.zeros((th*2,tw*3),np.uint8); A[:]=0
for i,k in enumerate('cslh'): A[(i//3)*th:(i//3+1)*th,(i%3)*tw:(i%3+1)*tw]=q8(enc(rs(g(L(k+'1_w')),tw,th),k))
A[th:2*th,tw:2*tw]=q8(np.clip(rs(L('c1_w')[...,3],tw,th),0,1))
Image.fromarray(A).save(D+kind+'-a.webp',quality=88,method=6)
c0=L('c1_c').shape; cw=704; ch=round(cw*BZ/BX); B=np.zeros((ch*4,cw*4),np.uint8); put=lambda x,y,v:B.__setitem__((slice(y*ch,(y+1)*ch),slice(x*cw,(x+1)*cw)),q8(v))
lm=lipmask(cw,ch,0); li=lipmask(cw,ch,-.0085)
for i,k in enumerate('cslh'):
    put(i,0,enc(rs(g(L(k+'1_c')),cw,ch),k))
    if kind=='std': v=rs(g(L(k+'0_c')),cw,ch); put(i,1,enc(np.maximum(v,0),k)); put(i,3,enc(np.maximum(fill(v,li),0),k))
put(0,2,np.clip(rs(L('c1_c')[...,3],cw,ch),0,1)); put(1,2,lm); put(2,2,np.clip(lm-li,0,1))
Image.fromarray(B).save(D+kind+'-b.webp',quality=90,method=6)
for k in 'cslh': print(k,'max',float(g(L(k+'1_w')).max()),end=' ')
print(kind,A.shape,os.path.getsize(D+kind+'-a.webp')//1024,'KB',B.shape,os.path.getsize(D+kind+'-b.webp')//1024,'KB')
