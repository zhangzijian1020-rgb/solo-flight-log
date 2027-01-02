import sys; sys.path.insert(0,'/home/claude/acx2')
from build import *
import mapbox_earcut as _ec, tips
os.makedirs(OUT,exist_ok=True)
A="A320-family/Models/Fuselage/res/"; Z=T(z=.83109)
def leapB(sg):   # 737 MAX：LEAP-1A 网格缩到 LEAP-1B 的尺寸，挂得更靠前、更高
    return None
B7="737-800YV/Models/"; W7="Boeing-777-Flightgear/777-VMD/Models/"
R3="Airbus_A330/Models/"; D7="787-family/Models/"
# 规则：(正则, 部件 or None=丢掉)，先匹配先算
A320R=[(r'wiper',DARK),(r'static|navglass|placard|cargo\d*\.inner|door[lr]\d\.inner|doorhinge|actuator|flapmech|nurbs|^rat|sidestay|^gear|light|torque|slidingtube|strut|wheels|fitting|lockstay|slavelink|cables|(gear|wing|aft|foreward)door.*inner|^mlgwingdoor',None),
  (r'^windsh',GLASS),(r'fan',FAN),(r'^intake',LIP),(r'^exhaust',METAL),(r'^engine.*\.inner',METAL),(r'^reverser.*inner',None),(r'^reverseractuators',None),(r'^enginefairing',PYLON),(r'^engine|^reverser',COWL),(r'^pylon',PYLON),
  (r'sharklet|fence',WINGLET),(r'rudder',FIN),(r'hstab|elevator',HSTAB),(r'wing|aileron|flap[lr]|slat|spoiler|fairing[lr]',WING),(r'.',BODY)]
B787R=[(r'wiper',DARK),(r'gear(?!.*door)|wheel|bright|dim|light|deflector|^cac|fans|cone$|^[lr]hring$|reversergrid|casing',None),(r'^window$',GLASS),(r'chrome$|slat_[ab]$',LIP),
  (r'^eng\dfan|^[lr]hfan$',FAN),(r'^front$',LIP),(r'engine(core)|inside|enginecore',METAL),(r'enge|reverser',COWL),(r'pylon|^wing$',PYLON),(r'^fin$|rudder',FIN),(r'stab|elevator',HSTAB),(r'wing|slat|flap|aileron|spoil|fairing$|ibdoor',WING),(r'.',BODY)]
A330R=[(r'gear(?!.*door)|wheel|light|sphere|noseradio|reverser\.[du][lr]\di|drag|pw\.nacelle|^cylinder@pw_inside',None),(r'windshield|@windshield_pane',GLASS),(r'^fan|fan\.cone',FAN),(r'^intake',LIP),(r'exhaust',METAL),(r'nacelle|reverser',COWL),(r'pylon\d',PYLON),
  (r'vstab|rudder',FIN),(r'hstab|elevator',HSTAB),(r'winglet',WINGLET),(r'^wing|flap|aileron|slat|spoiler|@wings_main|fairingpylons',WING),(r'.',BODY)]
B737R=[(r'gear|wheel|tire|tyre|strut|axle|rim|link|ww$|gdmid|gdouter|\.int$|circle|doorlf\.001|doorrhrear|dorrhfront|vstable|group|^mg|^mlg|landing|light|bearing',None),(r'windows\.ext|rearwindows\.ext',GLASS),(r'windows\.frame',GLASS),(r'^fan',FAN),
  (r'engnose$|engnose\.00[23]$|^no2engnose',LIP),(r'engcore|tailpipe|ductinner|apuex',METAL),(r'engnose|fancase|reverser',COWL),(r'pylon',PYLON),(r'vstab|rudder',FIN),(r'hstab|elevator',HSTAB),(r'winglet',WINGLET),(r'lhfairing|rhwtob|fuselage\.001|nacascoop',BODY),
  (r'ible|oble|slat',LIP),(r'wing|flap|aileron|fairing|panel|spoiler',WING),(r'.',BODY)]
B777R=[(r'^wiper\.[lr]$',DARK),(r'^(green|red)nav$|gear(?!door)(?!1$)|flare|wiperglace|sortiewc|spot|ctrlnd|plancher|sprite|verre|cubes[lr]|wheel|axle|tubing|brace|damper|support|hinge|light|lumiere|taxi|interieur|mur|cloison|sol|plafond|coca|fanta|bouteille|cafet|bar|galley|siege|seat|rideau|placar|^entry\d[lr][apg]$|porte auto|wctoil|toilet|cabin|carpet|entry\d*[lr]c|entry9|entry10|^fuselage\.006|cage|chrome1\.001|spot|hotesse|cockpit|steward|personel|cargo.*int|nurbs|strut|antenne?int|rod|lock|pivot|ferme|stair',None),
  (r'glassehublot|window mix ext',GLASS),(r'^[rl]fan',FAN),(r'inlets|engchrome$',LIP),(r'engchrome1|engines\.001|cone|nozzle|core',METAL),(r'^engines|revers|^moteur|^clapet',COWL),(r'^wings\.00[23]|pylon',PYLON),(r'tail$|rudder|^tail',FIN),(r'hstab|elevator',HSTAB),
  (r'wing|flap|slat|aileron|spoiler|^[lr]brake|ramdoor',WING),(r'.',BODY)]
A350R=[(r'^wiper\d',DARK),(r'gear|wheel|light|arm\d|scissor|strut|tire|tyre|lamp|fan2_eng|^wing\.text|^cube\.004|^cube\.030|^fuselage\.000|^sensors|cabin|interior|seat',None),(r'windshield',GLASS),(r'^fan_eng|cone_eng',FAN),(r'engine_chrome',LIP),(r'engine\.00|nozzle|exhaust|core',METAL),(r'nacelle|reverser|cowl',COWL),(r'pylon|^cube\.0(05|06|11|14)',PYLON),
  (r'rudder|vstab|^fin',FIN),(r'hstab|elevator',HSTAB),(r'winglet',WINGLET),(r'wing|flap|slat|aileron|spoiler|canoe|fairing|track',WING),(r'.',BODY)]
eng=lambda n:[(A+n+'.ac',Z)]
A32TEX={'Fuse-Main':'a320','engine-CFM56':'cfm56','engine-leap1a':'leap','engine-IAE-V2500':'v2500','engine-pwpp':'pw1100'}
B73TEX={'737-800':'b737','newwings':None,'Fairing':None,'HorzStab':None}
B77TEX={'AFR1':'b777_body','AFR1rac':'b777_body','AFR2':'b777_stab','AFR3':'b777_misc','AFR4':None,'AFR5':'b777_fin','AFR6':'b777_wing','AFR7':'b777_eng2','AFR8':'b777_eng'}
F7=[(B7+n+'.ac',I) for n in ("737-800","LWing","RWing","VertStab","HorzStab","winglet2")]
NOSL=[(r'sharklet',None)]; NOFE=[(r'fence',None)]     # 翼尖：2012 年以前的老 A320 是小三角端板，之后的是鲨鳍小翼
SPEC={
 'a320':dict(files=[(A+'A320-216.ac',Z)]+eng('CFM56'),rules=NOFE+A320R,tex=A32TEX,fan=36),
 'a320v':dict(files=[(A+'A320-216.ac',Z)]+eng('IAEV2500'),rules=NOFE+A320R,tex=A32TEX,fan=22),
 'a321':dict(files=[(A+'A320-216.ac',Z)]+eng('CFM56'),rules=NOFE+A320R,tex=A32TEX,fan=36,plug='a321'),
 'a21n':dict(files=[(A+'A320-216.ac',Z)]+eng('CFMLEAP1A'),rules=NOFE+A320R,tex=A32TEX,fan=18,plug='a321'),
 'a21np':dict(files=[(A+'A320-216.ac',Z)]+eng('PW1100G'),rules=NOFE+A320R,tex=A32TEX,fan=20,plug='a321'),
 'a20np':dict(files=[(A+'A320-216.ac',Z)]+eng('PW1100G'),rules=NOFE+A320R,tex=A32TEX,fan=20),
 'a20n':dict(files=[(A+'A320-216.ac',Z)]+eng('CFMLEAP1A'),rules=NOFE+A320R,tex=A32TEX,fan=18),
 'a321v':dict(files=[(A+'A320-216.ac',Z)]+eng('IAEV2500'),rules=NOFE+A320R,tex=A32TEX,fan=22,plug='a321'),
 'a320vf':dict(files=[(A+'A320-216.ac',Z)]+eng('IAEV2500'),rules=NOSL+A320R,tex=A32TEX,fan=22),
 'a321f':dict(files=[(A+'A320-216.ac',Z)]+eng('CFM56'),rules=NOSL+A320R,tex=A32TEX,fan=36,plug='a321'),
 'a321vf':dict(files=[(A+'A320-216.ac',Z)]+eng('IAEV2500'),rules=NOSL+A320R,tex=A32TEX,fan=22,plug='a321'),
 'c919':dict(files=[(A+'A320-216.ac',Z)]+eng('CFMLEAP1A'),rules=NOFE+A320R,tex=A32TEX,fan=18,plug='c919'),
 'b738':dict(files=F7,rules=[(r'winglet\.001',None)]+B737R,tex=B73TEX,fan=24,sub=1),
 'b738s':dict(files=F7,rules=[(r'winglet\.001',None)]+B737R,tex=B73TEX,fan=24,sub=1),
 'b38m':dict(files=F7+[(A+'CFMLEAP1A.ac',None)],rules=B737R,tex=dict(B73TEX,**A32TEX),fan=18,maxeng=True,sub=1),
 'b39m':dict(files=F7+[(A+'CFMLEAP1A.ac',None)],rules=B737R,tex=dict(B73TEX,**A32TEX),fan=18,maxeng=True,sub=1,plug='b39m'),
 'b737':dict(files=F7,rules=[(r'winglet\.001',None)]+B737R,tex=B73TEX,fan=24,sub=1,plug='b737'),
 'b772':dict(files=[(W7+'Liveries-200/777-200.ac',I)],rules=B777R,tex=B77TEX,fan=22),
 'b77w':dict(files=[(W7+'Liveries-300ER/777-300.ac',I)],rules=B777R,tex=B77TEX,fan=22),
 'b788':dict(files=[(D7+'787-8.ac',I),(D7+'GEnx.ac',I)],rules=B787R,tex={'787-8':'b788','787-9':'b789','787-10':None,'GEnx':'genx','Trent1000':None},fan=18),
 'b789':dict(files=[(D7+'787-9.ac',I),(D7+'GEnx.ac',I)],rules=B787R,tex={'787-9':'b789','787-10':None,'GEnx':'genx','Trent1000':None},fan=18),
 'a333':dict(files=[(R3+'a330-300-main.ac',I),(R3+'trent772b-60.ac',I)],rules=A330R,tex={'323_blank':'a330_343','343_blank':'a330_343','wings_main':'a330_wing','wings_tail':'a330_tail'},fan=26,sub=2),
 'a332':dict(files=[(R3+'a330-200-main.ac',I),(R3+'trent772b-60.ac',I)],rules=A330R,tex={'223_blank':'a330_243','243_blank':'a330_243','323_blank':'a330_343','343_blank':'a330_343','wings_main':'a330_wing','wings_tail':'a330_tail'},fan=26,sub=2),
 'a359':dict(files=[('/home/claude/fg/A350XWB/Models/A350XWB-900.ac',I)],rules=A350R,tex={'a350xwb':'a350','wings':'a350_wing'},fan=22),
}
META={'a320':('airbus',1),'a320v':('airbus',1),'a321':('airbus',1),'a21n':('airbus',1),'a21np':('airbus',1),'c919':('c919',1),'b738':('737',1),'b738s':('737',1),'b38m':('737',1),'b39m':('737',1),'b737':('737',1),'a20np':('airbus',1),'a20n':('airbus',1),'a320vf':('airbus',1),'a321f':('airbus',1),'a321vf':('airbus',1),'a321v':('airbus',1),'b772':('boeing',0),'b77w':('boeing',0),'b788':('787',0),'b789':('787',0),'a333':('airbus',0),'a332':('airbus',0),'a359':('a350',0)}
NOSEF={k:('c919' if k=='c919' else 'a350' if k=='a359' else 'a330' if k[:3]=='a33' else 'b787' if k[:3]=='b78' else 'b777' if k[:3]=='b77' else 'b737' if k[0]=='b' else 'a320') for k in META}
def official(mid,P,pt,nm,names):
    """737 MAX 和 C919：机翼平面、平尾、垂尾的位置对到厂家的三视图（机身加长之前做；d = 离机头的距离，按没有加长的机身算）"""
    if mid not in('b38m','b39m','c919','b738','b738s','b737'): return P      # 737NG 和 MAX 的机翼平面、平尾（14.35 米）是同一套
    xn=P[pt==BODY][:,:,0].max(); d=xn-P[:,:,0]; y=P[:,:,1]; z=np.abs(P[:,:,2]); sgn=np.sign(P[:,:,2]); en=np.array([bool(re.search('LEAP'+('' if mid in('b38m','b39m','c919') else '|eng|pylon|fancase|reverser|tailpipe|duct|apuex|^fan'),n,re.I)) for n in names])[nm]; W=np.isin(pt,[WING,LIP,PYLON])&~en; ip=np.interp
    if mid=='c919':
        k=ip(z,[2.2,5],[0,1]); d2=d-.13*k; y2=y+ip(z,[2.2,5,8,15,17],[0,.10,.15,.18,.19]); d=np.where(W[:,None],d2,d); y=np.where(W[:,None],y2,y); d0=24.94      # 前面还要插 1.066 米，所以 26 米处在这里是 24.94
        d=d+np.where(np.isin(pt,[BODY,GLASS,DARK,FIN,HSTAB])[:,None],.27*tips.smooth(d0,d0+6,d),0)
    else:
        zz=[2,3,3.5,6,7,10,13,16,17]; lm=ip(z,zz,[14.9,15.69,16.09,17.55,18.08,19.67,21.27,22.85,23.38]); tm=ip(z,zz,[21.18,21.18,21.18,21.29,21.58,22.47,23.37,24.24,24.53]); lo=17.85+.5363*(np.maximum(z,6)-7); to=ip(z,[6,7,10,13,16,16.65,17],[21.42,21.71,22.53,23.49,24.49,24.70,24.81]); k=tips.smooth(2.2,6.2,z); t=(d-lm)/(tm-lm)
        dl=np.where(z<6,-.22,lo-lm); dt=np.where(z<6,.12,to-tm); d=np.where(W[:,None],d+k*(dl*(1-t)+dt*t),d)
        H=pt==HSTAB; z=np.where(H[:,None],np.where(z>1.,1.+(z-1.)*(7.175-1.)/(z[H].max()-1.),z),z)       # 平尾翼展 14.35 米
    return np.stack([xn-d,y,sgn*z],-1)
def gather(mid,sp,verbose=False):
    P=[];U=[];pt=[];tx=[];nm=[];names=[];TX=[]
    for f,M in sp['files']:
        if M is None: M=Z
        for o in load(f,M):
            stem=os.path.basename(o['tex']).rsplit('.',1)[0] if o['tex'] else ''; key=o['name']+('@'+stem if stem else '')
            is_a=(f.startswith(A) and sp.get('maxeng'))
            p='x'
            for rx,pp in (A320R if is_a else sp['rules']):
                if re.search(rx,key if '@' in rx else o['name'],re.I): p=pp; break
            if p is None or p=='x': continue
            t=sp['tex'].get(stem); 
            if t not in TX: TX.append(t)
            V=o['V']
            if mid=='a359' and re.search(r'^(left|right)\.main\.door$',o['name']):
                sg=1 if V[:,2].mean()>0 else -1; h=np.array([0,-.52,sg*5.85]); q=V-h; V=np.c_[q[:,0],-np.abs(q[:,2])*1.0,sg*q[:,1]]+h
            if is_a:    # LEAP 短舱搬到 737 MAX 的位置
                if p==WING or p==BODY: continue
                sg=1 if V[:,2].mean()>0 else -1; c=np.array([4.6,-2.26,sg*5.625]); V=(V-c)*np.array([.90,.92,.96])+np.array([4.27,-1.84,sg*4.85])     # 位置和大小按波音图纸：进气口离机头 13.00 米、离中心线 4.82 米
            if mid=='c919' and 'LEAP' in f: V=V+np.array([.36,.38,.48 if V[:,2].mean()>0 else -.48])      # 中国商飞图纸：进气口离机头 12.08 米、离中心线 6.13 米
            q=V[o['F']]; P.append(q); U.append(o['UV']); pt.append(np.full(len(q),p)); tx.append(np.full(len(q),TX.index(t))); nm.append(np.full(len(q),len(names))); names.append(o['name'])
    P=np.concatenate(P); U=np.concatenate(U); pt=np.concatenate(pt); tx=np.concatenate(tx); nm=np.concatenate(nm)
    if mid=='a359':      # 风挡一圈换成连续的一张（nosemap.py 按蒙皮弧度补的）
        w=np.array([n.lower()=='windshield' for n in names])[nm]; T=np.load('/home/claude/acx2/nose/a350_patch.npy'); k=~w; P=np.concatenate([P[k],T]); U=np.concatenate([U[k],np.zeros((len(T),3,2))]); names.append('NosePatch')
        if None not in TX: TX.append(None)
        pt=np.r_[pt[k],np.full(len(T),GLASS)]; tx=np.r_[tx[k],np.full(len(T),TX.index(None))]; nm=np.r_[nm[k],np.full(len(T),len(names)-1)]
    if sp.get('maxeng'):  # 去掉 737NG 自己的发动机
        rm=np.isin(tx,[i for i,t in enumerate(TX) if t in(None,'b737')])&np.isin(pt,[COWL,LIP,METAL,FAN,PYLON])
        cen=P.mean(1); rm&=(np.abs(cen[:,2])>3.9)&(np.abs(cen[:,2])<6.4)&(cen[:,1]<.15)&~((pt==LIP)&(cen[:,1]>-.95)&(cen[:,0]<5.3)&(np.ptp(P[:,:,2],axis=1)>.0)&np.array([names[i].startswith(('ible','oble','slat','ibl','rhoble')) for i in nm]))
        rm|=np.isin(tx,[i for i,t in enumerate(TX) if t in(None,'b737')])&np.isin(pt,[COWL,METAL,FAN])&(np.abs(cen[:,2])>2.4)
        k=~rm; P,U,pt,tx,nm=P[k],U[k],pt[k],tx[k],nm[k]
    P=official(mid,P,pt,nm,names)
    P,U,pt,tx,nm=tips.apply(mid,P,U,pt,tx,nm,names,cut,WING,LIP,WINGLET,PYLON)
    return P,U,pt,tx,nm,names,TX
def plugs(P,U,ex,xs,sp_='A'):
    """加长机身：等直段原样复制再插进去（A321：前 8 框、后 5 框）。只动机身，机翼和发动机留在原位。
    前插段把机头往前推，后插段把机尾往后推。"""
    pt=ex[0]
    for (x0,x1,times,front) in xs:
        w=x0-x1; mv=np.isin(pt,[BODY,GLASS,DARK]+([] if front else [FIN,HSTAB])); cc=P.mean(1); far=(np.abs(cc[:,2])<2.4)&((cc[:,0]>x0+2) if front else (cc[:,0]<x1-3)); mv|=far; rest=(P[~mv],U[~mv],[e[~mv] for e in ex])
        F,B=cut(P[mv],U[mv],[e[mv] for e in ex],x1); F2,Md=cut(F[0],F[1],F[2],x0); dv=np.array([w,0,0]) if front else np.array([-w,0,0])
        if times<0:         # 缩短：整段拿掉，机头后移 / 机尾前移（顺手去掉被切到的天线）
            hi=lambda q:~((q[:,:,1].min(1)>2.5)&(np.abs(q[:,:,0].mean(1)-x1)<.7)) if not front else np.ones(len(q),bool)
            a,b=hi(F2[0]),hi(B[0]); parts=[(rest[0],rest[1],rest[2]),(B[0][b]-(0 if front else 1)*dv,B[1][b],[e[b] for e in B[2]]),(F2[0][a]-(1 if front else 0)*dv,F2[1][a],[e[a] for e in F2[2]])]
            P=np.concatenate([q[0] for q in parts]); U=np.concatenate([q[1] for q in parts]); ex=[np.concatenate([q[2][i] for q in parts]) for i in range(len(ex))]; pt=ex[0]; continue
        parts=[(rest[0],rest[1],rest[2]),(B[0]+(0 if front else 1)*times*dv,B[1],B[2]),(F2[0]+(1 if front else 0)*times*dv,F2[1],F2[2])]
        def flat(Q,k):          # 后插段本来微微上翘，复制的每一节都拉平，接缝处才不会有台阶
            if front or k==times: return Q
            bo=lambda x:np.interp(x,[x1,x0],[Md[0][np.abs(Md[0][:,:,0]-x1)<.02][:,1].min(),Md[0][np.abs(Md[0][:,:,0]-x0)<.02][:,1].min()]); q=Q.copy(); b0=bo(x0); b=bo(Q[:,:,0]); w=np.clip((1.-Q[:,:,1])/2.,0,1); q[:,:,1]=Q[:,:,1]+(b0-b)*w; return q
        top_,bot_=(2.79,-1.475) if sp_=='A' else (2.585,-1.42)
        ok=(Md[0][:,:,1].min(1)>bot_)&(Md[0][:,:,1].max(1)<top_); org=0 if front else times      # 天线只留原来那一个
        for k in range(times+1):
            s=np.ones(len(ok),bool) if k==org else ok; parts.append((flat(Md[0],k)[s]+k*dv,Md[1][s],[e[s] for e in Md[2]]))
        P=np.concatenate([q[0] for q in parts]); U=np.concatenate([q[1] for q in parts]); ex=[np.concatenate([q[2][i] for q in parts]) for i in range(len(ex))]; pt=ex[0]
    return P,U,ex
def c919_skin(P,U,pt,tx,nm,names,TX):
    sys.path.insert(0,'/home/claude/acx2/c919'); import body as B9
    names=list(names); TX=list(TX); q=P.reshape(-1,3); d=B9.XN-P[:,:,0]; y=P[:,:,1]-B9.YM; rh=B9.rho(np.c_[d.ravel(),y.ravel(),q[:,2]]).reshape(-1,3); dc=d.mean(1); yc=y.mean(1); yt=B9.S(np.clip(dc,.01,B9.LEN))[0]
    b=np.isin(pt,[BODY,GLASS,DARK]); kill=b&((dc<10.)|((dc>=10)&(dc<23.6)&((rh.max(1)<.015)|(yc>1.9)))|((dc>=23.6)&(dc<29.6))|((dc>=29.6)&(yc<yt+.03)))
    f=pt==FIN; 
    if f.any():       # 垂尾后缘按手册侧视图往后放 15 厘米
        dd=d[f]; lo=dd.min(); P[f,:,0]-=.15*np.clip((dd-33.)/(38.-33.),0,1)
    K=~kill; P,U,pt,tx,nm=P[K],U[K],pt[K],tx[K],nm[K]; i0=len(names); names.append('C9Skin'); names.append('C9Wiper'); names.append('C9Blade')
    def add(T,Uv,p,t,n):
        nonlocal P,U,pt,tx,nm
        if t not in TX: TX.append(t)
        T=np.stack([B9.XN-T[:,:,0],T[:,:,1]+B9.YM,T[:,:,2]],-1); g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); c=T.mean(1)-np.array([0,B9.YM,0]); c[:,0]=0; 
        if n==i0 and p==BODY: fl=(g*c).sum(1)<0; T[fl]=T[fl][:,[0,2,1]]; Uv=Uv.copy(); Uv[fl]=Uv[fl][:,[0,2,1]]
        P=np.concatenate([P,T]); U=np.concatenate([U,Uv]); pt=np.r_[pt,np.full(len(T),p)]; tx=np.r_[tx,np.full(len(T),TX.index(t))]; nm=np.r_[nm,np.full(len(T),n)]
    for (T,Uv),p,t in B9.skin(): add(T,Uv,dict(BODY=BODY,METAL=METAL,DARK=DARK)[p],t,i0)
    w=B9.wipers(); add(w,np.zeros((len(w),3,2)),DARK,None,i0+1)
    for d0,top in ((11.2,1),(25.7,1),(22.9,0)):       # 机背、机腹的刀形天线（照片里的位置）
        y0,y1=(1.97,2.33) if top else (-2.17,-2.50); A_=[(d0,y0),(d0+.42,y0),(d0+.44,y1),(d0+.30,y1)]; h=.016
        R_=[np.array([[x,v,s*h*(1 if j<2 else .5)] for j,(x,v) in enumerate(A_)]) for s in (1,-1)]; T=[[R_[0][a],R_[0][b_],R_[0][c_]] for a,b_,c_ in ((0,1,2),(0,2,3))]+[[R_[1][a],R_[1][b_],R_[1][c_]] for a,b_,c_ in ((0,2,1),(0,3,2))]
        for j in range(4): k=(j+1)%4; T+=[[R_[0][j],R_[1][j],R_[1][k]],[R_[0][j],R_[1][k],R_[0][k]]]
        add(np.array(T),np.zeros((len(T),3,2)),BODY,None,i0+2)
    return P,U,pt,tx,nm,names,TX
def fib(n):
    i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=math.pi*(1+5**.5)*i; return np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)]
def build(mid,quiet=False):
    sp=SPEC[mid]; P,U,pt,tx,nm,names,TX=gather(mid,sp)
    fans=[]
    for sg in(-1,1):
        m=(pt==FAN)&(P.mean(1)[:,2]*sg>0)
        if m.any():
            q=P[m].reshape(-1,3); r=max(np.ptp(q[:,1]),np.ptp(q[:,2]))/2; fans.append([float(q[:,0].max()-.35*r) ,float((q[:,1].max()+q[:,1].min())/2),float((q[:,2].max()+q[:,2].min())/2),float(r)])
    if mid in('b772','b77w'):      # 777 的进气道外壳整个被算成了金属唇口：在离前缘 0.42 米处切开，外表面改回发动机外壳
        c0=P.mean(1); e=(pt==LIP)&(np.abs(np.abs(c0[:,2])-abs(fans[0][2]))<2.3)&(np.abs(c0[:,1]-fans[0][1])<2.3)&(c0[:,0]>fans[0][0]-6); fr=P[e][:,:,0].max(); (P1,U1,x1),(P2,U2,x2)=cut(P[e],U[e],[pt[e],tx[e],nm[e]],fr-.42)
        c2=P2.mean(1); f=np.array(fans); k2=(c2[:,2]>0).astype(int); rr=np.hypot(c2[:,1]-f[k2,1],c2[:,2]-f[k2,2]); B=np.linspace(fr-6,fr,31); w=np.clip(np.digitize(c2[:,0],B)-1,0,29); ro=np.array([np.percentile(rr[w==b_],90) if (w==b_).any() else 9 for b_ in range(30)]); x2[0]=np.where(rr>ro[w]*.93,COWL,LIP)
        P=np.concatenate([P[~e],P1,P2]); U=np.concatenate([U[~e],U1,U2]); pt,tx,nm=[np.concatenate([a_[~e],b_,d_]) for a_,b_,d_ in zip((pt,tx,nm),x1,x2)]
    k=pt!=FAN; cx=P.mean(1)
    for f in fans: k&=~((np.hypot(cx[:,1]-f[1],cx[:,2]-f[2])<f[3]*.93)&(cx[:,0]>f[0]-.2*f[3])&(cx[:,0]<f[0]+1.1*f[3]))     # 风扇前面的假风扇圆盘
    P,U,pt,tx,nm=P[k],U[k],pt[k],tx[k],nm[k]
    a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1); k=a>2e-7; P,U,pt,tx,nm=P[k],U[k],pt[k],tx[k],nm[k]
    if sp.get('plug'):
        fus=np.isin(pt,[BODY,GLASS,DARK]); sel=PLUG[sp['plug']]
        P2,U2,ex=plugs(P,U,[pt,tx,nm],sel,'B' if sp['plug'][0]=='b' else 'A'); P,U,(pt,tx,nm)=P2,U2,ex
    if mid=='c919': P,U,pt,tx,nm,names,TX=c919_skin(P,U,pt,tx,nm,names,TX)
    # 机翼、平尾、发动机不能跟着切 —— 等直段切口都选在没有它们的地方（见 PLUG）
    for lvl in range(sp.get('sub',0)):      # 面数太低的机身、短舱按曲面细分，轮廓变圆
        isf=np.array([bool(re.match('fuselage|cylinder',n)) for n in names]+[False])[nm]
        m=(np.isin(pt,[BODY])&isf) if lvl else np.isin(pt,[BODY,GLASS] if mid[:2]=='b7' or mid[:2]=='b3' else [BODY,COWL,GLASS]); N=smooth_normals(P[m],60); p2,n2,u2,ex=pn_subdiv(P[m],N,U[m],[pt[m],tx[m],nm[m]])
        P=np.concatenate([P[~m],p2]); U=np.concatenate([U[~m],u2]); pt,tx,nm=[np.concatenate([a[~m],b]) for a,b in zip((pt,tx,nm),ex)]
    if sp.get('sub') and mid[0]=='b':      # 737 的机身是 8 米长的细长三角形：切成 1.2 米一段，机翼根部的阴影才不会拖成一条黑线
        for xc in np.arange(P[:,:,0].min()+1.,P[:,:,0].max()-.5,1.2):
            m=pt==BODY; F_,B_=cut(P[m],U[m],[pt[m],tx[m],nm[m]],xc); P=np.concatenate([P[~m],F_[0],B_[0]]); U=np.concatenate([U[~m],F_[1],B_[1]]); pt,tx,nm=[np.concatenate([q[~m],u_,v_]) for q,u_,v_ in zip((pt,tx,nm),F_[2],B_[2])]
    # 机身截面
    ids=np.unique(nm[pt==BODY]); big=max(ids,key=lambda i:np.ptp(P[(nm==i)&(pt==BODY)][:,:,0])); sk=np.array([names[i]==names[big] for i in nm])&(pt==BODY)
    S=sample(P[sk],160000); S=np.r_[S,P[sk].reshape(-1,3)]
    AB=P[pt==BODY].reshape(-1,3); AB=AB[(np.abs(AB[:,2])<1.6)]; xn0=S[:,0].max(); keep=(np.abs(S[:,2])>.42)|((xn0-S[:,0])<.5*np.ptp(S[:,0])); xt=min(S[:,0].min(),AB[:,0].min()); xh=max(xn0,AB[:,0].max()); lowt=S[(S[:,0]<S[:,0].min()+.4)&(np.abs(S[:,2])>.05)]; ytl=float(np.median(lowt[:,1])) if len(lowt) else 1.; SA=sample(P[pt==BODY],80000,5); SA=SA[SA[:,0]>xn0-.6]
    if mid=='c919': xt=xh-38.9
    xn,L,st,pr,R=profile(np.r_[S[keep],SA,[[xt,ytl,0.05]]*20,[[xh,float(AB[np.argmax(AB[:,0]),1]),0.02]]*20])
    yc=pr[:,0]-pr[:,2]; ym=float(np.median(yc[(st>.3*L)&(st<.6*L)])); off=np.array([xn-L/2,ym,0]); P=P-off; pr[:,0]-=ym; pr[:,1]-=ym
    for f in fans: f[0]-=off[0]; f[1]-=ym
    prof=lambda x:np.stack([np.interp(L/2-x,st,pr[:,j]) for j in range(3)],-1)
    c=P.mean(1); q=prof(c[:,0]); d=L/2-c[:,0]
    fin=(pt==BODY)&(c[:,1]>q[:,0]+.10)&(d>.55*L)&(np.abs(c[:,2])<.75); pt[fin]=FIN
    cyl=np.where(pr[:,2]>.97*R)[0]; nose=float(st[cyl[0]]); tail0=float(st[cyl[-1]])
    # 窗洞补玻璃
    add=[]; add2=[]; nh=0; R0=RayMeshIntersector(trimesh.Trimesh(P.reshape(-1,3),np.arange(len(P)*3).reshape(-1,3),process=False))
    def covered(lp,cc,o):       # 这圈开口边后面其实有蒙皮（只是没焊在一起），就不是洞
        q=np.r_[[cc],cc+(lp-cc)*.55]; l,ri,_=R0.intersects_location(q+o*.5,np.repeat(-o[None],len(q),0),multiple_hits=False); d=np.full(len(q),9.); d[ri]=np.linalg.norm(l-(q+o*.5)[ri],axis=1)
        return (d<.5+.075+.12*(np.ptp(lp,axis=0).max()>1.)).mean()>.45
    for lp in loops(P[sk&(pt==BODY)]) if not sp.get('noholes') else []:
        cc=lp.mean(0); per=np.linalg.norm(np.roll(lp,-1,0)-lp,axis=1).sum(); g=prof(cc[0]); f=(cc[1]-(g[0]-g[2]))/max(g[2],.1); ar=.5*np.linalg.norm(np.cross(lp-cc,np.roll(lp,-1,0)-cc).sum(0)); dn=L/2-cc[0]
        if dn<nose*1.2 and 9<=per<16 and np.ptp(lp[:,0])>.6 and cc[1]>g[0]-g[2]:      # 整圈风挡是一个洞：绕机头展开后切三角
            th=np.arctan2(lp[:,2],lp[:,0]-lp[:,0].min()+1.5); tr=_ec.triangulate_float64(np.c_[th*3,lp[:,1]].copy(),np.array([len(lp)],np.uint32)).reshape(-1,3); q2=lp-nrm(np.c_[np.full(len(lp),.35),np.full(len(lp),.3),lp[:,2]/max(np.abs(lp[:,2]).max(),.1)])*.02; nh+=1
            for a_,b_,c_ in tr.tolist(): add.append([q2[a_],q2[b_],q2[c_]])
            continue
        if dn<nose*1.2 and 3<per<9 and abs(cc[2])<.3 and f<-.6:       # 前起落架舱门没建模：补成关上的样子
            if not covered(lp,cc,np.array([0,-1.,0])):
                for i in range(len(lp)): add2.append([lp[i],lp[(i+1)%len(lp)],cc])
            continue
        if (dn<nose*1.2 and .5<per<9 and ar>.04 and f>-.15) or (.3<per<2.2 and ar>.03 and -.3<f<.7 and .06*L<dn<.85*L):
            o=np.array([0,cc[1]-(g[0]-g[2]),cc[2]]); o=o/max(np.linalg.norm(o),1e-9)
            if covered(lp,cc,o): continue
            ring=lp-o*.012; ce=cc-o*.012; nh+=1
            for i in range(len(lp)): add.append([ring[i],ring[(i+1)%len(lp)],ce])
    if add: add=np.array(add); P=np.concatenate([P,add]); U=np.concatenate([U,np.zeros((len(add),3,2))]); pt=np.r_[pt,np.full(len(add),GLASS)]; tx=np.r_[tx,np.full(len(add),-1)]; nm=np.r_[nm,np.full(len(add),-1)]
    if add2: add=np.array(add2); P=np.concatenate([P,add]); U=np.concatenate([U,np.zeros((len(add),3,2))]); pt=np.r_[pt,np.full(len(add),BODY)]; tx=np.r_[tx,np.full(len(add),-1)]; nm=np.r_[nm,np.full(len(add),-1)]
    tx=np.where(np.isin(tx,[i for i,t in enumerate(TX) if t is None]),-1,tx)
    # 内部看不见的三角形去掉、朝向统一
    msh=trimesh.Trimesh(P.reshape(-1,3),np.arange(len(P)*3).reshape(-1,3),process=False); RI=RayMeshIntersector(msh)
    fn=nrm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])); cen=P.mean(1); D=fib(40)
    def openness(o,n,D):
        res=np.zeros(len(o)); w=np.zeros(len(o))
        for dv in D:
            cs=n@dv; m=cs>.05; 
            if not m.any(): continue
            h=RI.intersects_any(o[m],np.repeat(dv[None],m.sum(),0)); res[m]+=(~h)*cs[m]; w[m]+=cs[m]
        return res/np.maximum(w,1e-9)
    up=openness(cen+fn*.006,fn,D); dn=openness(cen-fn*.006,-fn,D)
    vis=np.maximum(up,dn)>.012
    # 大三角形可能只有一部分露在外面：重心看不见的再查几个点（面越大查得越多）
    ar=.5*np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1); D2=fib(22)
    e=.04; W3=[(1-2*e,e,e),(e,1-2*e,e),(e,e,1-2*e)]; W6=[(.49,.49,.02),(.02,.49,.49),(.49,.02,.49),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7)]; W12=[((1-t)*(1-s)+.0,t*(1-s)+.0,s) for t in(.02,.25,.5,.75,.98) for s in(.02,.12,.3,.55,.8)]
    for WS,mn in ((W3,.0004),(W6,.01),(W12,.12)):
        for w3 in WS:
            h=np.where(~vis&(ar>mn))[0]
            if not len(h): break
            o=(P[h]*np.array(w3)[None,:,None]).sum(1); u2=openness(o+fn[h]*.006,fn[h],D2); d2=openness(o-fn[h]*.006,-fn[h],D2); g2=np.maximum(u2,d2)>.02; vis[h[g2]]=True; up[h[g2]]=u2[g2]; dn[h[g2]]=d2[g2]
    vis|=pt==GLASS; flip=dn>up
    P[flip]=P[flip][:,[0,2,1]]; U[flip]=U[flip][:,[0,2,1]]
    n0=len(P); P,U,pt,tx,nm=P[vis],U[vis],pt[vis],tx[vis],nm[vis]
    if os.environ.get('DBG'): np.savez('/tmp/dbg_'+mid,P=P,nm=nm,pt=pt,tx=tx,names=np.array(names),L=L)
    # 法线（机身整体焊接，其余按夹角）
    N=smooth_normals(P,40)
    for (x0,x1,times,front) in ([q for q in PLUG[sp['plug']] if q[2]>0] if sp.get('plug') else []):      # 加长段是等截面：法线只跟截面角度走，每节之间看不出接缝
        a,b=((x1,x0+times*(x0-x1)) if front else (x1-times*(x0-x1),x0)); a-=off[0]; b-=off[0]
        if front is False or len(PLUG[sp['plug']])>1: pass
        if mid=='c919': break
        m=(pt==BODY)&np.array([i>=0 and names[i] in('Fuselage','fuselage') for i in nm])&(P[:,:,0].min(1)>a-.02)&(P[:,:,0].max(1)<b+.02)
        q=P[m].reshape(-1,3); yy=q[:,1]-(.5*(q[:,1].max()+q[:,1].min())); rr=np.hypot(yy,q[:,2]); g=(rr>1.85 if sp['plug'][0]!='b' else rr>1.72); nv=N[m].reshape(-1,3)
        ar=np.repeat(np.linalg.norm(np.cross(P[m][:,1]-P[m][:,0],P[m][:,2]-P[m][:,0]),axis=1),3); th=np.arctan2(q[:,2],yy); bins=np.linspace(-math.pi,math.pi,121); c_=.5*(bins[1:]+bins[:-1]); ix=np.clip(np.digitize(th,bins)-1,0,119); acc=np.zeros((120,2))
        np.add.at(acc,ix[g],nv[g][:,1:]*ar[g][:,None]); K=np.array([1,2,3,2,1.])
        acc=np.stack([np.convolve(np.r_[acc[-4:,j],acc[:,j],acc[:4,j]],K,'same')[4:-4] for j in(0,1)],1); acc=nrm(acc); cc=np.r_[c_-2*math.pi,c_,c_+2*math.pi]; ny=np.interp(th,cc,np.tile(acc[:,0],3)); nz=np.interp(th,cc,np.tile(acc[:,1],3))
        nn=nrm(np.c_[np.zeros(len(q)),ny,nz]); g&=(nn*nv).sum(1)>.9; nv[g]=nn[g]; N[m]=nv.reshape(-1,3,3)
    # 合并顶点
    M=len(P); uvq=U.reshape(-1,2); uvq=uvq-np.floor(uvq.reshape(M,3,2).min(1)+1e-6).repeat(3,0) if True else uvq
    key=np.c_[np.round(P.reshape(-1,3)/2e-3),np.round(N.reshape(-1,3)*40),np.round(uvq*4096),np.repeat(pt,3),np.repeat(tx,3)].astype(np.int64)
    _,idx,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); V=P.reshape(-1,3)[idx]; VN=N.reshape(-1,3)[idx]; VU=uvq[idx]; vp=np.repeat(pt,3)[idx].astype(np.uint8); vt=np.repeat(tx,3)[idx]; F=inv.reshape(-1,3)
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
    msh=trimesh.Trimesh(P.reshape(-1,3),np.arange(len(P)*3).reshape(-1,3),process=False); RI=RayMeshIntersector(msh)
    ao=openness(V+VN*.02,VN,fib(110))
    # 涂装坐标
    g=prof(V[:,0]); hw=np.maximum(g[:,2],.05); ycv=g[:,0]-g[:,2]; lv=np.zeros((len(V),2)); mb=np.isin(vp,[BODY,DARK,GLASS]); lv[mb,0]=(V[mb,1]-ycv[mb])/hw[mb]; lv[mb,1]=hw[mb]
    mf=vp==FIN; fi={}
    if mf.any():
        fs=sample(P[pt==FIN],30000); y1=float(fs[:,1].max()); y0=float(np.median(prof(fs[:,0])[:,0])); v=(fs[:,1]-y0)/(y1-y0); B=np.linspace(-.1,1,23); le=[];te=[];bc=[]
        for b0,b1 in zip(B[:-1],B[1:]):
            s=fs[(v>=b0)&(v<=b1)]
            if len(s)>20: le.append(float(np.percentile(s[:,0],99.6))); te.append(float(np.percentile(s[:,0],.4))); bc.append(float((b0+b1)/2))
        hb=np.histogram(fs[:,0],np.arange(-L/2-1,L/2,.2)); k=int(np.searchsorted(hb[1],np.interp(.35,bc,le)))-1      # 整流条最前端：从垂尾往前数，断开了就停（前面的天线不算）
        while k+2<len(hb[0]) and hb[0][k+1:k+3].sum()>0: k+=1
        xd=float(hb[1][k+1])
        fi=dict(xd=round(xd,3),y0=round(y0,3),y1=round(y1,3),v=[round(a,3) for a in bc],le=[round(a,3) for a in le],te=[round(a,3) for a in te]); vv=np.clip((V[mf,1]-y0)/(y1-y0),-.3,1); LE=np.interp(vv,bc,le); TE=np.interp(vv,bc,te); lv[mf,0]=np.clip((LE-V[mf,0])/np.maximum(LE-TE,.05),0,1); lv[mf,1]=vv
    mw=vp==WINGLET
    if mw.any(): jk=mid if mid in tips.JOINT else 'fence' if sp['rules'][0][0]=='sharklet' else 'sharklet'; lv[mw,0],lv[mw,1]=tips.coords(V,mw,tips.JOINT[jk][0]-ym,jk=='fence')
    for sg in(1,-1):
        s=np.isin(vp,[COWL,LIP,METAL])&(V[:,2]*sg>0)&(V[:,1]<q[:,0].max()); 
        cw=(vp==COWL)&(V[:,2]*sg>0)
        if cw.any():
            xa,xb=V[cw,0].max(),V[cw,0].min(); lv[cw,0]=(xa-V[cw,0])/max(xa-xb,.1); g_=[f for f in fans if f[2]*sg>0] or [[0,V[cw,1].mean(),V[cw,2].mean(),1]]; ry,rz=V[cw,1]-g_[0][1],V[cw,2]-g_[0][2]
            lv[cw,1]=((ry*VN[cw,1]+rz*VN[cw,2])/np.maximum(np.hypot(ry,rz),.01)>-.25)      # 1 = 外表面，0 = 进气道和喷口的内壁（不上涂装）
    W=V[np.isin(vp,[WING,WINGLET,LIP])]; lt={}
    for sg,n in((1,'R'),(-1,'L')):
        s=W[W[:,2]*sg>0]; z=np.abs(s[:,2]).max(); t=s[np.abs(s[:,2])>z-.5]; t1=s[np.abs(np.abs(s[:,2])-16.6)<.14] if mid in('b38m','b39m') else t; lt['nav'+n]=[float(t1[:,0].max()),float(t1[np.argmax(t1[:,0]),1]),float(sg*(16.6 if mid in('b38m','b39m') else z))]; lt['str'+n]=[float(t[:,0].min()),float(t[np.argmin(t[:,0]),1]),float(sg*z)]
    Bv=V[vp==BODY]; lt['tail']=[float(Bv[:,0].min()),float(Bv[np.argmin(Bv[:,0]),1]),0]; lt['bcnT']=[float(.05*L),float(prof(np.array([.05*L]))[0,0])+.12,0]; lt['bcnB']=[0.,float(Bv[(np.abs(Bv[:,0])<1)][:,1].min())-.08,0]
    lt={k:[round(x,3) for x in v] for k,v in lt.items()}
    gk=(vp==GLASS)&(V[:,0]>L/2-nose*1.25)&(V[:,1]>-.2); ck_=[]
    if gk.sum()>8:
        from scipy.spatial import ConvexHull
        q2=V[gk][:,:2]; hv=q2[ConvexHull(q2).vertices]; ck_=[[round(float(a),3),round(float(b),3)] for a,b in hv]
    # 按贴图分组排序
    ft=vt[F[:,0]]; o=np.argsort(ft,kind='stable'); F=F[o]; ft=ft[o]; grp=[]
    for t in np.unique(ft): w=np.where(ft==t)[0]; grp.append([TX[t] if t>=0 else '',int(w[0]*3),int(len(w)*3)])
    lo,hi=V.min(0),V.max(0); sc=np.maximum(hi-lo,1e-6); ulo,uhi=VU.min(0),VU.max(0); us=np.maximum(uhi-ulo,1e-6); n=len(V)
    ck,nb=META[mid]; NJ=json.load(open('/home/claude/acx2/nose/noses.json')); nf=NOSEF[mid]; nose_=dict(NJ[nf],f=nf,c=[round(float(L)/2-NJ[nf]['c'][0],4),round(NJ[nf]['c'][1]-ym,4)]) if nf in NJ else None
    h=dict(id=mid,v=2,cock=ck_,nw=nose_,L=round(float(L),3),nose=round(nose,3),tail0=round(tail0,3),R=round(R,3),lo=lo.round(5).tolist(),hi=hi.round(5).tolist(),ulo=ulo.round(6).tolist(),uhi=uhi.round(6).tolist(),nv=n,ni=int(F.size),i32=n>65535,groups=grp,fans=[[round(x,3) for x in f] for f in fans],blades=sp['fan'],lights=lt,fin=fi,span=round(float(np.abs(V[:,2]).max()*2),2),ck=ck,narrow=nb,holes=nh,
        prof=[[round(float(a),3) for a in pr[::5,0]],[round(float(a),3) for a in pr[::5,2]]])
    hj=json.dumps(h,separators=(',',':')).encode(); hj+=b' '*((4-len(hj)%4)%4); buf=b'SFM2'+struct.pack('<I',len(hj))+hj
    pad=lambda b:b+b'\0'*((4-len(b)%4)%4)
    buf+=pad(np.round((V-lo)/sc*65534-32767).astype('<i2').tobytes())+pad(np.round(VN*127).astype(np.int8).tobytes())+pad(vp.tobytes())+pad(np.round((VU-ulo)/us*65535).astype('<u2').tobytes())+pad(np.round(np.clip(lv,-3.2,3.2)*10000).astype('<i2').tobytes())+pad(np.round(np.clip(ao,0,1)*255).astype(np.uint8).tobytes())+pad(F.astype('<u4' if n>65535 else '<u2').tobytes())
    gz=gzip.compress(buf,9); open(OUT+mid+'.bin.gz','wb').write(gz)
    cn={PN[p]:int((vp[F[:,0]]==p).sum()) for p in np.unique(vp)}
    print(f"{mid}: L={L:.1f} span={h['span']} R={R:.2f} nose={nose:.1f} tail0={tail0:.1f} tris {n0}->{len(F)} v={n} holes={nh} gz={len(gz)//1024}KB fans={[f[3].__round__(2) for f in fans]} tex={[g[0] for g in grp]}",cn)
PLUG={'a321':[(8.793,8.26,8,True),(-5.227,-5.7886,5,False)],'c919':[(8.793,8.26,2,True)],'b39m':[(7.445,6.937,3,True),(-3.236,-3.744,2,False)],'b737':[(8.97,5.922,-1,True),(-2.22,-5.268,-1,False)]}   # 切口都避开舷窗、舱门和翼身整流罩
if __name__=='__main__':
    for k in sys.argv[1:] or SPEC: build(k)
