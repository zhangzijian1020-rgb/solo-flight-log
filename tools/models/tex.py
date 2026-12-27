import cv2, numpy as np, os
S='/home/claude/src3d/'; O='/home/claude/acx2/tex/'; os.makedirs(O,exist_ok=True)
rd=lambda f:cv2.imread(f if f.startswith('/') else S+f,cv2.IMREAD_UNCHANGED)
def rgb(im,bg=255):
    if im.ndim==2: return cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
    if im.shape[2]==4:
        a=im[...,3:].astype(np.float32)/255; return np.clip(im[...,:3]*a+bg*(1-a),0,255).astype(np.uint8)
    return im[...,:3].copy()
def sat(im):
    f=im.astype(np.int16); return (f.max(2)-f.min(2))
lum=lambda a:(a[...,0]*.114+a[...,1]*.587+a[...,2]*.299).astype(np.float32)
def save(n,im,size):
    if im.shape[0]!=size: im=cv2.resize(im,(size,int(size*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA)
    cv2.imwrite(O+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,88]); print(n,im.shape[:2],os.path.getsize(O+n+'.webp')//1024,'KB')
def flat(im,minfrac=.0012,K=61):
    """底漆是一块块纯色：纯色像素=1，其余=亮度/附近底色"""
    q=(im>>2).astype(np.int32); code=q[...,0]<<12|q[...,1]<<6|q[...,2]
    u,c=np.unique(code,return_counts=True); big=u[c>code.size*minfrac]; isflat=np.isin(code,big)
    base=cv2.medianBlur(im,K); lb=np.maximum(lum(base),1); l=lum(im); r=l/lb
    r[isflat]=1; r[lum(base)<45]=1; return np.clip(r,0,1.03)
def fill(im,mask,d=5,val=None):
    mask=cv2.dilate(mask.astype(np.uint8),np.ones((d,d),np.uint8))>0; o=im.copy(); o[mask]=(255,255,255) if val is None else val; o[lum(o)>246]=255; return o
def main():
    im=rgb(rd('A320-family/Models/Fuselage/res/Fuse-Main.png')); r=flat(im)
    d=np.clip(r[...,None]*246,0,255).astype(np.uint8).repeat(3,2)
    red=(im[...,2].astype(int)-im[...,1]>60)&(im[...,2].astype(int)-im[...,0]>50); d[red]=im[red]
    # N680AW 注册号涂掉
    H,W=d.shape[:2]
    for (x0,y0,x1,y1) in ((905,152,976,174),(905,430,976,452)): d[int(y0/1400*H):int(y1/1400*H),int(x0/1400*W):int(x1/1400*W)]=246
    for (y0,y1) in ((.095,.165),(.27,.335)): d[int(y0*H):int(y1*H),:int(.0335*W)]=246      # 机头贴图边缘的描线会拖成黑印
    save('a320',d,4096); save('a320_2k',d,2048)
    for n,f in (('cfm56','CFM/2k/CFM56-white'),('leap','CFM-NEO/2k/CFM-LEAP-white'),('v2500','IAE/2k/IAE-V2500-white'),('pw1100','PW-NEO/2k/PW1127-white')):
        e=rgb(rd('A320-family/Models/Liveries/%s.png'%f)); H,W=e.shape[:2]
        if n=='pw1100':
            for (x0,y0,x1,y1) in ((.145,.245,.26,.325),(.145,.665,.26,.75)): e[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=255
        save(n,e,2048)
    # 737
    a=rgb(rd('/tmp/x737/l_00.png')).astype(np.float32)
    for k in ('03',):
        l=rd('/tmp/x737/l_%s.png'%k)
        if l.shape[2]==4: al=l[...,3:].astype(np.float32)/255; a=a*(1-al)+l[...,:3]*al
    save('b737',np.clip(a*1.095,0,255).astype(np.uint8),2048)
    save('b737_fan',rgb(rd('737-800YV/Models/fans-spiral.png')),1024)
    # 787
    a=rgb(rd('787-family/Models/787-9.png')); save('b789',a,4096); save('b789_2k',a,2048)
    a=rgb(rd('787-family/Models/787-8.png')); save('b788',a,4096); save('b788_2k',a,2048)
    save('genx',rgb(rd('787-family/Models/GEnx.png')),2048)
    # A330
    for n in ('343_blank','243_blank'): save('a330_'+n[:3],rgb(rd('Airbus_A330/Models/%s.png'%n)),2048)
    save('a330_wing',rgb(rd('Airbus_A330/Models/wings_main.png')),1024); save('a330_tail',rgb(rd('Airbus_A330/Models/wings_tail.png')),1024); save('rr_fan',rgb(rd('Airbus_A330/Models/rr_fan.png')),1024)
    # 777
    B='Boeing-777-Flightgear/777-VMD/Models/Liveries-300ER/'
    a=rgb(rd(B+'AFR1.png')); H,W=a.shape[:2]; m=np.zeros((H,W),bool); s=sat(a)>26; m[:,:int(.63*W)]=s[:,:int(.63*W)]
    m|=(lum(a)<150)&(np.arange(W)[None,:]>.19*W)&(np.arange(W)[None,:]<.60*W)&(((np.arange(H)[:,None]<.38*H)&(np.arange(H)[:,None]>.0))|((np.arange(H)[:,None]>.5*H)&(np.arange(H)[:,None]<.66*H)&(np.arange(W)[None,:]>.46*W)))&(sat(a)>10)
    for (x0,y0,x1,y1) in ((.2,.066,.28,.082),(.2,.19,.28,.207)): m[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=True
    a=fill(a,m,9); save('b777_body',a,2048)
    a=rgb(rd(B+'AFR5.png')); H,W=a.shape[:2]; m=np.zeros((H,W),bool); yy,xx=np.mgrid[0:H,0:W]; reg=(xx>.53*W)&(yy>.2*H); m[reg]=(sat(a)[reg]>14); a=fill(a,m,9); save('b777_fin',a,2048)
    save('b777_wing',rgb(rd(B+'AFR6.png')),2048); save('b777_stab',rgb(rd(B+'AFR2.png')),1024)
    a=rgb(rd(B+'AFR8.png')); H,W=a.shape[:2]; yy,xx=np.mgrid[0:H,0:W]; reg=(xx>.665*W)&(xx<.84*W)&(((yy>.13*H)&(yy<.285*H))|((yy>.6*H)&(yy<.735*H)))
    m=np.zeros((H,W),bool); m[reg]=(a[...,0].astype(int)-a[...,2]>14)[reg]|(lum(a)[reg]<150)&(sat(a)[reg]>10); a=fill(a,m,9); save('b777_eng',a,2048)
    save('b777_misc',rgb(rd(B+'AFR3.png')),1024); save('b777_eng2',rgb(rd(B+'AFR7.png')),1024)
    # A350
    a=rgb(rd('/home/claude/fg/A350XWB/Models/a350xwb.png')); H,W=a.shape[:2]; yy,xx=np.mgrid[0:H,0:W]
    keep=(xx>.835*W)&(yy>.75*H); m=((sat(a)>16)|(lum(a)<120))&~keep; a=fill(a,m,7); save('a350',a,2048)
    save('a350_wing',rgb(rd('/home/claude/fg/A350XWB/Models/wings.png')),2048)
if __name__=='__main__': main()
