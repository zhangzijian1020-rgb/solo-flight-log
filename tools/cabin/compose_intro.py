"""把开场那扇窗的几种光加起来，存成网页用的图。"""
import numpy as np, os, base64, io, math, sys
from PIL import Image
O='/home/claude/bl/out/'; D='/home/claude/stand_src/override/intro/'; os.makedirs(D,exist_ok=True)
W,H=3400,2108; BW,BH=.22,.28; EX,EZ=1.0,.62
def up(a,w,h): return np.stack([np.asarray(Image.fromarray(a[...,i],mode='F').resize((w,h),Image.BICUBIC)) for i in range(a.shape[2])],-1)
def load(n):
    w=up(np.load(O+n+'_w.npy').astype(np.float32),W,H); c=np.load(O+n+'_c.npy').astype(np.float32); ch,cw=c.shape[:2]; x0=(W-cw)//2; y0=(H-ch)//2
    f=np.minimum.outer(np.minimum(np.arange(ch),np.arange(ch)[::-1]),np.full(cw,1e9)); g=np.minimum.outer(np.full(ch,1e9),np.minimum(np.arange(cw),np.arange(cw)[::-1])); m=np.clip(np.minimum(f,g)/36,0,1)[...,None]
    w[y0:y0+ch,x0:x0+cw]=w[y0:y0+ch,x0:x0+cw]*(1-m)+c*m; return w
def lip(n=96,g=0.0):
    E,DD=.62,.054; a=.1165+.0121+g; b=.1590+.0151+g; P=[]
    for i in range(n):
        t=2*math.pi*i/n; c,s=math.cos(t),math.sin(t); x=a*math.copysign(abs(c)**(2/2.9),c); z=b*math.copysign(abs(s)**(2/2.9),s); y=DD+.0046-(1.75-math.sqrt(1.75**2-z*z))*.45; k=E/(E+y); P.append((x*k,z*k))
    return P
def tone(x): x=np.maximum(x,0); return np.clip(1-np.exp(-x),0,1)**(1/2.2)
warm=np.array([1.,.79,.56]); cool=np.array([.60,.74,1.]); sky=np.array([.80,.91,1.10]); gold=np.array([1.,.72,.40])
def mix(o,kr,kc,ks,kl):
    v=0
    for p,k,t in (('r',kr,warm),('c',kc,cool),('s',ks,sky),('l',kl,gold)): v=v+load('F_%s%d'%(p,o))[...,:3]*k*t
    return v
a1=np.clip(load('F_c1')[...,3],0,1)
A=mix(0,1.6,.10,3.4,4.6); B=mix(1,.70,.85,9.5,.75); Bd=mix(1,1.6,.10,.05,.0)
yy,xx=np.mgrid[0:H,0:W]; X=(xx+.5)/W*2*EX-EX; Z=EZ-(yy+.5)/H*2*EZ
from PIL import ImageDraw
def poly(g): im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon([((x+EX)/(2*EX)*W,(EZ-z)/(2*EZ)*H) for x,z in lip(240,g)],fill=255); return np.asarray(im).astype(np.float32)[...,None]/255
mk=poly(0); Aout=A*(1-mk)+Bd*mk; ring=np.clip(mk-poly(-.0085),0,1)
from PIL import ImageFilter
def gb(a,r):        # 三次盒式模糊 ≈ 高斯模糊
    a=a.astype(np.float64); n=max(1,int(r*1.0))
    for ax in (0,1):
        for _ in range(3):
            p=np.concatenate([np.repeat(np.take(a,[0],ax),n+1,ax),a,np.repeat(np.take(a,[-1],ax),n,ax)],ax); c=np.cumsum(p,ax); k=2*n+1; sl=lambda i,j:tuple(slice(i,j) if q==ax else slice(None) for q in range(a.ndim)); a=(c[sl(k,None)]-c[sl(0,-k)])/k
    return a.astype(np.float32)
def fill(v,m):      # 遮光板本身：把窗框边上那圈漏光去掉，再把板面往外延伸，推上去的时候才像一整块板
    o=v*m; done=m.copy()
    for r in (6,14,30,64,130):
        bl=lambda a: gb(a,r)
        w=bl(m); q=bl(v*m)/np.maximum(w,1e-4); t=np.clip(w*40,0,1)*(1-done); o=o+q*t; done=done+t
    return o
_y0,_y1,_x0,_x1=700,1408,1420,1980; Sh=A.copy(); Sh[_y0:_y1,_x0:_x1]=fill(A[_y0:_y1,_x0:_x1],poly(-.0085)[_y0:_y1,_x0:_x1])
rng=np.random.default_rng(3); dn=lambda v:(np.clip(tone(v)*255+rng.uniform(-.5,.5,v.shape),0,255)).astype(np.uint8)
def save(n,v,al=None,box=None,q=82):
    im=Image.fromarray(dn(v)); 
    if al is not None: im.putalpha(Image.fromarray((al*255+.5).astype(np.uint8)))
    if box: im=im.crop(box)
    im.save(D+n+'.webp',quality=q+6,method=6,alpha_quality=90); print(n,im.size,os.path.getsize(D+n+'.webp')//1024,'KB'); return im
mb=(int(W*.34),0,int(W*.66),H)
save('a',Aout,a1); save('b',B,a1); save('a-m',Aout,a1,mb); save('b-m',B,a1,mb)
sb=(round(W*.4325),round(H*.3508),round(W*(.4325+.135)),round(H*(.3508+.2984))); save('s',Sh,None,(sb[0],sb[1],sb[2],round((.62+.1652)/1.24*H)),88); save('r',A,ring[...,0],sb,88)
lq=Image.fromarray(dn(A)).resize((64,40),Image.LANCZOS); b=io.BytesIO(); lq.save(b,'WEBP',quality=50); open('/home/claude/stand_src/new_lq.txt','w').write('data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode())
open('/home/claude/stand_src/new_lip.txt','w').write(','.join('%.3f%% %.3f%%'%((x+EX)/(2*EX)*100,(EZ-z)/(2*EZ)*100) for x,z in lip(80,.0004)))
# 看一眼：关着、半开、全开
def comp(p):
    e=min(1,p*1.25); base=tone(Aout)*(1-e)+tone(B)*e; bg=np.array([.05,.10,.22]); g=np.hypot((X)*1.0,(Z))<.085; o=base*a1[...,None]+np.where(g[...,None],np.array([.16,.32,.62]),bg*.2)*(1-a1[...,None])
    dy=int(p*.3245*W/2); sh=np.roll(tone(Sh),-dy,0); lim=(Z>(-.1652+p*.3245))[...,None]*mk; rr=ring*max(0,1-p*6); return (o*(1-lim)+sh*lim)*(1-rr)+tone(A)*rr
P=np.concatenate([comp(p)[180:1928:3,::3] for p in (0,.06,.5,1)],0); Image.fromarray((P*255).astype(np.uint8)).save('/tmp/in_comp.jpg',quality=90); print(P.shape)
