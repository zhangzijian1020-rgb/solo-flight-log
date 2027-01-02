"""机场周围真实的道路和街区（OpenStreetMap）＋ 真实的夜光亮度（NASA 黑色大理石 500 米）＋ 跑道灯（OurAirports 的跑道坐标）→ 网站夜景用的压缩文件
   一个区域一个 .bin（gzip）：头（JSON）、大路折线（单位 2 米的整数）、每条路的级别和亮度、小街的 30 米栅格和 360 米一格的夜光亮度"""
import sys,os,json,gzip,math,csv,glob,numpy as np
from PIL import Image
OUT='/home/claude/stand_src/override/data/real/'; os.makedirs(OUT+'st',exist_ok=True); os.makedirs(OUT+'night',exist_ok=True); ND='/home/claude/real/night/'
_t={}
def tile(r,c):
    if (r,c) not in _t:
        f=ND+'%d_%d.webp'%(r,c); a=None
        if os.path.exists(f): a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32); a=np.clip((np.maximum(a[...,0],a[...,1]*.9)-9)/246,0,1)
        _t[(r,c)]=a
    return _t[(r,c)]
def light(lat,lon):
    lat=np.asarray(lat,float); lon=(np.asarray(lon,float)+180)%360; y=(90-lat)/2.25; x=lon/2.25; r=np.floor(y).astype(int); c=np.floor(x).astype(int); o=np.zeros(lat.shape,np.float32)
    for q in set(zip(r.ravel().tolist(),c.ravel().tolist())):
        t=tile(*q); m=(r==q[0])&(c==q[1])
        if t is not None: o[m]=t[np.clip(((y[m]-q[0])*512).astype(int),0,511),np.clip(((x[m]-q[1])*512).astype(int),0,511)]
    return o
def dp(P,tol):
    n=len(P); k=np.zeros(n,bool); k[[0,-1]]=True; st=[(0,n-1)]
    while st:
        a,b=st.pop()
        if b-a<2: continue
        d=P[b]-P[a]; L=math.hypot(*d); q=P[a+1:b]-P[a]; e=np.abs(q[:,0]*d[1]-q[:,1]*d[0])/L if L>1e-6 else np.hypot(q[:,0],q[:,1]); i=int(e.argmax())
        if e[i]>tol: j=a+1+i; k[j]=True; st+=[(a,j),(j,b)]
    return k
RWY={}
for r in csv.DictReader(open('/tmp/oa/runways.csv',encoding='utf8')):
    if r['closed']=='1' or r['lighted']!='1' or not all(r[q] for q in('le_latitude_deg','le_longitude_deg','he_latitude_deg','he_longitude_deg','width_ft')): continue
    RWY.setdefault(r['airport_ident'],[]).append([float(r[q]) for q in('le_longitude_deg','le_latitude_deg','he_longitude_deg','he_latitude_deg')]+[float(r['width_ft'])*.3048])
def area(k):
    z=np.load('/home/claude/real/roads/%s.npz'%k); w,s,e,n=z['box']; lo0,la0=(w+e)/2,(s+n)/2; kx=111320*math.cos(math.radians(la0)); ky=110950.; xy=z['xy']/1e5; X=np.c_[(xy[:,0]-lo0)*kx,(xy[:,1]-la0)*ky]; of=z['of']; cl=z['c']; lit=z['lit']; PT=[];CN=[];CB=[]; hx,hy=(e-w)/2*kx,(n-s)/2*ky
    for i in range(len(of)-1):
        P=X[of[i]:of[i+1]]; 
        if len(P)<2: continue
        m=(np.abs(P[:,0])<hx)&(np.abs(P[:,1])<hy)
        if not m.any(): continue
        P=np.clip(P,-65000,65000); P=P[dp(P,6.)]
        # 长路切成一公里多一段，亮度按各段所在的地方取
        Q=[P[0]]
        for a,b in zip(P,P[1:]):
            d=math.hypot(*(b-a)); u=int(d//1300)
            for j in range(1,u+1): Q.append(a+(b-a)*j/(u+1))
            Q.append(b)
        Q=np.array(Q); S=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; a=0
        while a<len(Q)-1:
            b=a+1
            while b<len(Q)-1 and S[b]-S[a]<1100: b+=1
            G=Q[a:b+1]; c_=G.mean(0); g=float(light(la0+c_[1]/ky,lo0+c_[0]/kx))
            if lit[i]==1: g=max(g,.35)      # 地图上写明有路灯／没路灯的，按它写的
            if lit[i]==0: g=0
            q=int(min(31,round(31*min(1,g))))
            if q>=4: PT.append(np.round(G/2).astype(np.int32)); CN.append(len(G)); CB.append(int(cl[i])*32+q)
            a=b
    # 小街：30 米一格，格子里有没有一条有路灯的小街（一位）；另存一张 360 米一格的夜光亮度
    R=z['res']>0; H,W=R.shape; f=12; H2,W2=-(-H//f),-(-W//f); la=n-(np.arange(H2)+.5)*f/H*(n-s); lo=w+(np.arange(W2)+.5)*f/W*(e-w); LA,LO=np.meshgrid(la,lo,indexing='ij'); g=light(LA,LO); G=np.round(np.clip(g,0,1)*255).astype(np.uint8)
    R&=np.repeat(np.repeat(g>.10,f,0),f,1)[:H,:W]; W8=-(-W//8)*8; B=np.zeros((H,W8),np.uint8); B[:,:W]=R; bits=np.packbits(B,axis=1)
    P=np.vstack(PT); cn=np.array(CN); D=P.copy(); st=np.r_[0,np.cumsum(cn)[:-1]]; D[1:]-=P[:-1]; D[st]=P[st]-np.r_[np.zeros((1,2),int),P[st[:-1]]]      # 差分：每条路的第一点相对上一条路的第一点
    assert np.abs(P).max()<32768      # 坐标都在 ±65 公里以内；差分按 16 位回绕
    rw=[]; 
    for ic,L in RWY.items():
        for r in L:
            if w<r[0]<e and s<r[1]<n: rw.append([round((r[0]-lo0)*kx,1),round((r[1]-la0)*ky,1),round((r[2]-lo0)*kx,1),round((r[3]-la0)*ky,1),round(r[4],1)])
    hd=dict(lo0=round(lo0,6),la0=round(la0,6),kx=round(kx,2),ky=ky,hx=round(hx),hy=round(hy),n=len(P),m=len(cn),w=W,h=H,w2=W2,h2=H2,wb=W8//8,lit=int(R.sum()),cx=round(kx*(e-w)/W,4),cy=round(ky*(n-s)/H,4),rw=rw); hb=json.dumps(hd,separators=(',',':')).encode(); hb+=b' '*((-4-len(hb))%4)
    # 排法：x 的低字节、高字节分开放，压得更小
    def split(a): a=(a&65535).astype('<u2').tobytes(); b=np.frombuffer(a,np.uint8); return b[0::2].tobytes()+b[1::2].tobytes()
    ps=np.minimum(255,cn).astype(np.uint8); assert cn.max()<256
    raw=len(hb).to_bytes(4,'little')+hb+split(D[:,0])+split(D[:,1])+ps.tobytes()+np.array(CB,np.uint8).tobytes()+bits.tobytes()+G.tobytes(); b=gzip.compress(raw,9,mtime=0); open(OUT+'st/%s.bin'%k,'wb').write(b); km=sum(float(np.hypot(*np.diff(p,axis=0).T).sum())*2/1000 for p in PT)
    print(k,'路',len(cn),'点',len(P),'亮着的公里',round(km),'小街格',int(R.sum()),'跑道',len(rw),'大小 KB',len(b)//1024,flush=True); return hd
if __name__=='__main__':
    A={}
    for f in sorted(glob.glob('/home/claude/real/roads/*.npz')):
        k=os.path.basename(f)[:3]
        if k=='IST': continue      # 伊斯坦布尔那两班起落时天都亮了
        h=area(k); A[k]=[h['lo0'],h['la0'],round(h['hx']/1000,1),round(h['hy']/1000,1)]
    N=[]; tot=0
    for f in sorted(glob.glob(ND+'*.webp')):
        q=os.path.basename(f)[:-5]; t=tile(*map(int,q.split('_')))
        if t is None or t.max()<.12 or (t>.1).sum()<6: continue
        g=OUT+'night/'+q+'.webp'; Image.fromarray(np.round(t*255).astype(np.uint8)).save(g,quality=72,method=6); N.append(q); tot+=os.path.getsize(g)
    json.dump(dict(area=A,night=N),open(OUT+'night.json','w'),separators=(',',':')); print('夜光瓦片',len(N),tot//1024,'KB')
