"""驾驶舱窗：从每种机型的开源模型里取出每块窗玻璃和窗框的真实轮廓，做成“到边缘有多远”的小图（距离图），网页里按它画玻璃、密封条、窗框。
坐标：从驾驶舱里的一点 C 往外看，横轴 = 方位角（0 = 正前方，向两侧对称），纵轴 = 仰角。距离按蒙皮上的米数算。
输出：nose/<机型族>.webp（无损；R = 离玻璃边多远，里正外负；G = 离窗框外沿多远；B = 第几块玻璃）和 nose/noses.json"""
import sys,os,re,json,math,numpy as np; sys.path.insert(0,'/home/claude/acx2')
from build import *
from make import A,Z,B7,W7,R3,D7
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
OD='/home/claude/acx2/nose/'; os.makedirs(OD,exist_ok=True)
RG=.128      # 距离图的量程：±12.8 厘米
# files；skin = 蒙皮；pane = 玻璃；frame = 窗框（外沿）；C = (离机头, 比机头尖高)；az/el = 展开范围（度）；r = 玻璃圆角半径
FAM={
 'a320':dict(f=[(A+'A320-216.ac',Z)],skin=r'^fuselage$|^windsheild$',frame=r'^windsheild',glass='alpha',C=(3.3,.74),az=(0,120),el=(-14,48),r=.05),
 'a330':dict(f=[(R3+'a330-300-main.ac',I)],skin=r'^fuselage|^windshield$|^cylinder',pane=r'^windshield@',frame=r'^windshield@|@windshield_pane',glass='part',C=(3.35,1.05),az=(0,120),el=(-12,42),r=.05),
 'b737':dict(f=[(B7+'737-800.ac',I)],skin=r'^fuselage$|^windows\.(ext|frame)',pane=r'^windows\.ext',frame=r'^windows\.(ext|frame)',glass='part',C=(3.1,.78),az=(0,120),el=(-12,42),r=.035),
 'b777':dict(f=[(W7+'Liveries-300ER/777-300.ac',I)],skin=r'^fuselage(\.003)?$',glass='hole',C=(2.75,.02),az=(0,120),el=(-14,40),r=.045),
 'b787':dict(f=[(D7+'787-9.ac',I)],skin=r'^fuselage(\.001|\.004)?$|^window$',pane=r'^window@',glass='part',C=(3.5,1.50),az=(0,120),el=(-14,48),r=.05),
 'a350':dict(f=[('/home/claude/fg/A350XWB/Models/A350XWB-900.ac',I)],skin=r'^fuselage$|^windshield$',frame='mask',glass='a350',C=(3.1,.75),az=(0,120),el=(-12,42),r=.02),
}
def soup(fam):
    F=FAM[fam]; P=[];U=[];nm=[];names=[];tx=[];TX=[]
    for f,M in F['f']:
        for o in load(f,M):
            stem=os.path.basename(o['tex']).rsplit('.',1)[0] if o['tex'] else ''; key=o['name']+'@'+stem
            if not re.search(F['skin'],o['name'],re.I): continue
            V=o['V'][o['F']]; P.append(V); U.append(o['UV']); nm.append(np.full(len(V),len(names))); names.append(key)
            if o['tex'] not in TX: TX.append(o['tex'])
            tx.append(np.full(len(V),TX.index(o['tex'])))
    return np.concatenate(P),np.concatenate(U),np.concatenate(nm),names,np.concatenate(tx),TX
def cast(P,c,D):
    """每条射线由里往外的全部交点：返回 (射线号, 三角形号, 距离, 位置)"""
    R=RayMeshIntersector(trimesh.Trimesh(P.reshape(-1,3),np.arange(len(P)*3).reshape(-1,3),process=False)); A_=[]
    for s in range(0,len(D),400000):
        d=D[s:s+400000]; loc,ri,ti=R.intersects_location(np.repeat(c[None],len(d),0),d,multiple_hits=True); A_.append((ri+s,ti,np.linalg.norm(loc-c,axis=1),loc))
    ri,ti,r,loc=[np.concatenate([a[i] for a in A_]) for i in range(4)]; o=np.lexsort((r,ri)); return ri[o],ti[o],r[o],loc[o]
def sdf(mask,X,rad=0.):
    """mask 在蒙皮上的有向距离（米）。X = 每格的三维位置。rad：先缩再放，把尖角变成圆角"""
    M0=int(mask.shape[1]*.22); mask=np.concatenate([mask[:,:M0][:,::-1],mask],1); X=np.concatenate([(X[:,:M0]*np.array([1,1,-1.]))[:,::-1],X],1)      # 机身左右对称：中线另一侧也算进来
    H,W=mask.shape
    def one(m):
        e=ndi.binary_dilation(m)&~m; i=m&ndi.binary_dilation(~m)          # 边界两侧的格子，取中点当边界
        pts=[]
        for ax,sh in ((0,1),(1,1)):
            a=np.take(m,range(1,H),0)!=np.take(m,range(0,H-1),0) if ax==0 else m[:,1:]!=m[:,:-1]
            if ax==0: pts.append(.5*(X[1:][a]+X[:-1][a]))
            else: pts.append(.5*(X[:,1:][a]+X[:,:-1][a]))
        pts=np.concatenate(pts); pts=pts[np.isfinite(pts).all(1)]; d,_=cKDTree(pts).query(X.reshape(-1,3),distance_upper_bound=.6); d=np.where(np.isfinite(d),d,.6).reshape(H,W); return np.where(m,d,-d)
    d=one(mask)
    if rad>0: d=one(d>rad)+rad
    return d[:,M0:]
def run(fam,W=2048,H=None,out=1024):
    F=FAM[fam]; P,U,nm,names,tx,TX=soup(fam); q=P.reshape(-1,3); tip=q[np.argmax(q[:,0])]; xn=float(tip[0]); m=P[:,:,0].max(1)>xn-9; P,U,nm,tx=P[m],U[m],nm[m],tx[m]
    c=np.array([xn-F['C'][0],tip[1]+F['C'][1],0.]); a0,a1=np.radians(F['az']); e0,e1=np.radians(F['el']); H=H or int(round(W*(e1-e0)/(a1-a0)/32)*32)
    az=a0+(np.arange(W)+.5)/W*(a1-a0); el=e1-(np.arange(H)+.5)/H*(e1-e0); AZ,EL=np.meshgrid(az,el); D=np.stack([np.cos(EL)*np.cos(AZ),np.sin(EL),np.cos(EL)*np.sin(AZ)],-1).reshape(-1,3)
    ri,ti,r,loc=cast(P,c,D); n=W*H; isf=lambda rx:np.array([bool(re.search(rx,s,re.I)) for s in names])[nm]
    last=np.full(n,-1); last[ri]=np.arange(len(ri)); hit=last>=0; rad=np.full(n,np.nan); rad[hit]=r[last[hit]]
    pane=np.zeros(n,bool); frame=np.zeros(n,bool)
    if F['glass']=='part':
        g=isf(F['pane'])[ti]; lst=np.zeros(len(ri),bool); lst[last[hit]]=True; pane[ri[g&lst]]=True          # 最外面一层是玻璃才算
    elif F['glass']=='alpha':       # A320：玻璃在贴图上是半透明的
        s=isf(F['frame'])[ti]; i=np.where(s)[0]; im=np.asarray(Image.open(TX[tx[ti[i[0]]]]).convert('RGBA'))/255.; hh,ww=im.shape[:2]; bc=trimesh.triangles.points_to_barycentric(P[ti[i]],loc[i]); uv=(U[ti[i]]*bc[:,:,None]).sum(1); px=im[((1-np.mod(uv[:,1],1))*hh).astype(int)%hh,(np.mod(uv[:,0],1)*ww).astype(int)%ww]; pane[ri[i]]=px[:,3]<.97
    elif F['glass']=='hole': pane=~hit
    elif F['glass']=='a350':        # 贴图上黑色的是面罩，面罩里透明或浅色的是玻璃
        i=np.arange(len(ri)); im=np.asarray(Image.open([t for t in TX if t][0]).convert('RGBA'))/255.; hh,ww=im.shape[:2]; bc=trimesh.triangles.points_to_barycentric(P[ti],loc); uv=(U[ti]*bc[:,:,None]).sum(1); px=im[((1-np.mod(uv[:,1],1))*hh).astype(int)%hh,(np.mod(uv[:,0],1)*ww).astype(int)%ww]; w=isf(r'^windshield')[ti]; pane[ri[w&(px[:,:3].mean(1)>.35)]]=True; frame=np.zeros(n,bool); frame[ri[w]]=True; frame|=~hit
    if F.get('frame') and F['frame']!='mask': frame[ri[isf(F['frame'])[ti]]]=True
    pane=pane.reshape(H,W); frame=frame.reshape(H,W); rad=rad.reshape(H,W)
    # 只留窗那一带的几块
    lb,k=ndi.label(pane); keep=[]
    for j in range(1,k+1):
        s=lb==j; 
        if s.sum()<W*H*.002: continue
        yy,xx=np.where(s); keep.append((xx.mean(),j,int(s.sum()),round(float(np.degrees(az[xx.min()])),1),round(float(np.degrees(az[xx.max()])),1),round(float(np.degrees(el[yy.max()])),1),round(float(np.degrees(el[yy.min()])),1)))
    keep.sort(); return F,P,nm,names,c,xn,tip,az,el,pane,frame,rad,lb,keep,(ri,ti,r,loc,D)
STY={  # 密封条宽、窗框宽、窗框样式（0 机身漆色 1 金属灰 2 黑色面罩）、玻璃有多平（1 = 完全平板）
 'a320':(.016,.055,0,.9),'a330':(.016,.060,0,.9),'b737':(.014,.060,1,.9),'b777':(.016,.060,1,.85),'b787':(.016,.060,0,.45),'a350':(.014,.0,2,.45),'c919':(.016,.062,1,.45)}
def finish(fam,pane,frame,X,az,el,c,tip,xn,W,H,r,sty,out=1024,masks=None,ym0=0.):
    """距离图 + 每块玻璃的朝向 + 舱内布置用的几个数"""
    pane=ndi.binary_opening(pane,np.ones((3,3)),iterations=4); lb,k=ndi.label(pane); ok=[]
    for j in range(1,k+1):
        s_=lb==j; yy,xx=np.where(s_)
        if s_.sum()<W*H*.004 or xx.max()>W-4 or yy.max()>H-4: continue
        ok.append((xx.mean(),j))
    ok.sort(); pane=np.isin(lb,[j for _,j in ok]); print(fam,'玻璃',len(ok))
    d=sdf(pane,X,r); wf=sty[1]
    if frame is not None: f=sdf(frame,X,.22 if fam=='a350' else .03)
    else:            # 没有单独的窗框：玻璃外扩再收一点，立柱处连成一片
        k_={'c919':.16,'b787':.03}.get(fam,.05); e=d>-(wf+k_); f=sdf(e,X,0)-k_
    # 玻璃编号：离哪块近算哪块；正中的立柱归第一块
    best=np.full(d.shape,9.); pid=np.zeros(d.shape)
    for n,(_,j) in enumerate(ok):
        q=X[lb==j]; t=cKDTree(q[::7]); dd,_=t.query(X.reshape(-1,3)); dd=dd.reshape(d.shape); m=dd<best; best[m]=dd[m]; pid[m]=n
    nrmv=[]; 
    for _,j in ok:
        q=X[lb==j]; q0=q.mean(0); _,_,vt=np.linalg.svd(q[::11]-q0,full_matrices=False); nv=vt[2]; nv=nv*np.sign(nv@(q0-c)); nrmv.append([round(float(v),4) for v in nv])
    fr=X[lb==ok[0][1]]; lo=fr[fr[:,1]<np.percentile(fr[:,1],6)]; sill=float(fr[:,1].min()); base=float(np.percentile(lo[:,0],97)); top=float(np.percentile(X[pane][:,1],99)); back=float(X[pane][:,0].min())
    # 机头这一段蒙皮近似成椭球：算视线穿过驾驶舱后从哪里出去
    A_=X[(el[:,None]>math.radians(-6))&np.ones_like(pane)].reshape(-1,3)[::97]; M=np.c_[A_[:,0]-c[0],(A_[:,0]-c[0])**2,A_[:,1]-c[1],(A_[:,1]-c[1])**2,A_[:,2]**2]; s5,*_=np.linalg.lstsq(M,np.ones(len(M)),rcond=None)
    b1,a1,b2,a2,a3=s5; cx,cy=-b1/2/a1,-b2/2/a2; k0=1+a1*cx*cx+a2*cy*cy; rr=[math.sqrt(abs(k0/a)) for a in (a1,a2,a3)]
    im=np.zeros((H,W,3)); im[...,0]=d/RG*.5+.5; im[...,1]=f/RG*.5+.5; im[...,2]=pid/3.; OH=int(round(H*out/W)); J=[Image.fromarray(im[...,i].astype(np.float32)).resize((out,OH),Image.BOX if i<2 else Image.NEAREST) for i in range(3)]
    Image.fromarray((np.stack([np.asarray(j) for j in J],-1)*255).round().clip(0,255).astype(np.uint8)).save(OD+fam+'.webp',lossless=True,quality=100,method=6)
    xn=json.load(open(OD+'nose_x.json')).get(fam,xn)      # 真正的机头尖（雷达罩是另一个物体时，蒙皮那一段不到头）
    o=dict(c=[round(xn-float(c[0]),4),round(float(c[1]),4)],az=round(float(az[-1]+(az[1]-az[0])/2),5),el=[round(float(el[-1]-(el[0]-el[1])/2),5),round(float(el[0]+(el[0]-el[1])/2),5)],n=nrmv,sty=list(sty),sill=round(sill-float(c[1]),3),base=round(base-float(c[0]),3),top=round(top-float(c[1]),3),back=round(back-float(c[0]),3),el0=[round(float(cx),3),round(float(cy),3)],er=[round(v,3) for v in rr],tip=round(float(tip[1]),3))
    if fam=='a350':
        st=10; XS=X[::st,::st]; fs=f[::st,::st]; ok=fs>-.035; T=[]
        for i in range(XS.shape[0]-1):
            for j in range(XS.shape[1]-1):
                if ok[i,j] or ok[i+1,j] or ok[i,j+1] or ok[i+1,j+1]: a,b,c_,d_=XS[i,j],XS[i+1,j],XS[i+1,j+1],XS[i,j+1]; T+=[[a,b,c_],[a,c_,d_]]
            j=0
            if ok[i,0] or ok[i+1,0]: a,b=XS[i,0],XS[i+1,0]; m=np.array([1,1,-1.]); T+=[[a*m,b*m,b],[a*m,b,a]]          # 正中那条缝
        T=np.array(T); L_=(T*np.array([1,1,-1.]))[:,[0,2,1]]; np.save(OD+'a350_patch.npy',np.concatenate([T,L_]))
    print('  ',o,os.path.getsize(OD+fam+'.webp')//1024,'KB'); return o,d,f,pid
def fillrad(rad):
    """洞里的蒙皮位置：用周围的补（拉普拉斯平滑）"""
    bad=~np.isfinite(rad); i=ndi.distance_transform_edt(bad,return_distances=False,return_indices=True); q=rad[tuple(i)]
    for it in range(400): q=np.where(bad,ndi.uniform_filter(q,9),q)
    return q
def make(fam,W=2400):
    F,P,nm,names,c,xn,tip,az,el,pane,frame,rad,lb,keep,_=run(fam,W); H=len(el)
    if F['glass']=='hole':
        rad=fillrad(rad)
    rad=fillrad(rad) if not np.isfinite(rad).all() else rad
    AZ,EL=np.meshgrid(az,el); D=np.stack([np.cos(EL)*np.cos(AZ),np.sin(EL),np.cos(EL)*np.sin(AZ)],-1); X=c+D*rad[...,None]
    fr=frame if F.get('frame') and fam!='a320' else None
    if fr is not None: lf,k=ndi.label(fr|pane); big=np.argmax(ndi.sum(fr|pane,lf,range(1,k+1)))+1; fr=ndi.binary_fill_holes(lf==big)
    return finish(fam,pane,fr,X,az,el,c,tip,xn,W,H,F['r'],STY[fam])
def make_c919(W=2400):
    """C919：玻璃的角来自照片平差；蒙皮是 c919/body.py 的机头"""
    sys.path.insert(0,'/home/claude/acx2/c919'); import body as B9
    from matplotlib.path import Path
    (T,_),_,_=B9.skin()[0]; P=np.stack([B9.XN-T[:,:,0],T[:,:,1]+B9.YM,T[:,:,2]],-1); c=np.array([B9.XN-3.4,B9.YM+.02,0.]); a0,a1=0,math.radians(120); e0,e1=math.radians(-14),math.radians(44); H=int(round(W*(e1-e0)/(a1-a0)/32)*32)
    az=a0+(np.arange(W)+.5)/W*(a1-a0); el=e1-(np.arange(H)+.5)/H*(e1-e0); AZ,EL=np.meshgrid(az,el); D=np.stack([np.cos(EL)*np.cos(AZ),np.sin(EL),np.cos(EL)*np.sin(AZ)],-1).reshape(-1,3); ri,ti,r,loc=cast(P,c,D); X=np.full((W*H,3),np.nan); X[ri]=loc; X=X.reshape(H,W,3); bad=~np.isfinite(X[...,0])
    if bad.any(): i=ndi.distance_transform_edt(bad,return_distances=False,return_indices=True); X=X[tuple(i)]
    G=lambda n:np.array([B9.XN-B9.PP[n][0],B9.PP[n][1]+B9.YM,B9.PP[n][2]]); pane=np.zeros((H,W),bool); grid=np.c_[AZ.ravel(),EL.ravel()]
    F3,F4=G('F3').copy(),G('F4').copy(); F3[2]=.075; F4[2]=.060        # 正中立柱：手册正视图，玻璃离中线约 7 厘米
    for poly in ([G('F1'),G('F2'),F3,F4],[G('S2'),G('S3'),G('S4'),G('S5'),G('S1')]):
        q=[]; 
        for a,b in zip(poly,poly[1:]+poly[:1]):
            for t in np.linspace(0,1,24,endpoint=False): v=a+(b-a)*t-c; q.append((math.atan2(v[2],v[0]),math.atan2(v[1],math.hypot(v[0],v[2]))))
        pane|=Path(q).contains_points(grid).reshape(H,W)
    return finish('c919',pane,None,X,az,el,c,np.array([B9.XN,B9.YM-.96,0]),B9.XN,W,H,.065,STY['c919'])
if __name__=='__main__':
    jp=OD+'noses.json'; R=json.load(open(jp)) if os.path.exists(jp) else {}
    for fam in sys.argv[1:] or [*FAM,'c919']:
        R[fam]=(make_c919() if fam=='c919' else make(fam))[0]; json.dump(R,open(jp,'w'),indent=0)
