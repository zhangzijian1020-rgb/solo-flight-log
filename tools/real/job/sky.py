"""某一班飞过的那几个小时，天上有什么：
   1. 美国国家海洋和大气管理局的全球天气资料（GFS，0.25 度，每小时）：沿航迹各个高度的云量、气温、风；
   2. 卫星云图：东亚、太平洋、新西兰用向日葵 9 号（云顶高度、云检测，2 公里），美国一侧用 GOES-18，其余用全球拼图（GMGSI，约 8 公里，每小时）。
   每个格子用飞机离它最近那一刻的那张。用法：sky.py 航班序号"""
import sys,os,json,math,time,subprocess,re,datetime as D,urllib.request,urllib.parse,numpy as np,traceback
from concurrent.futures import ThreadPoolExecutor
i=int(sys.argv[1]); F=json.load(open('job/routes.json')); f=F[i]; key=f['k'].replace('|','_'); os.makedirs('out/sky',exist_ok=True); os.makedirs('tmp',exist_ok=True); LOG=open(f'out/sky/{key}.log','w'); T0=time.time()
def log(*a): s=f'[{time.time()-T0:6.0f}] '+' '.join(map(str,a)); print(s,flush=True); LOG.write(s+'\n'); LOG.flush()
def get(u,rng=None,n=5,to=240):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={**({'Range':f'bytes={rng[0]}-{rng[1]}'} if rng else {}),'User-Agent':'solo-flight-log'}),timeout=to).read()
        except Exception as e:
            if getattr(e,'code',0) in (403,404): return None
            time.sleep(2*(k+1))
    return None
t=np.array(f['t'],float); la=np.array(f['la'],float); lo=np.array(f['lo'],float); lo=np.degrees(np.unwrap(np.radians(lo)));
if lo.mean()<-180: lo+=360
log(key,'points',len(t),D.datetime.fromtimestamp(t[0],D.timezone.utc),D.datetime.fromtimestamp(t[-1],D.timezone.utc),la.min(),la.max(),lo.min(),lo.max())
# ---------- GFS ----------
LV=[1000,975,950,925,900,850,800,750,700,650,600,550,500,450,400,350,300,250,200,150,100]; VR=['TCDC','TMP','UGRD','VGRD','HGT','RH']
def gfs(v):      # v: 整点（秒）→ {变量:[层,361x? 网格]}
    import eccodes as ec
    dt=D.datetime.fromtimestamp(v,D.timezone.utc); cy=dt.replace(hour=dt.hour//6*6); fh=int((dt-cy).total_seconds()//3600)
    if fh==0: cy-=D.timedelta(hours=6); fh=6      # 分析场里没有分层云量，用上一次的 6 小时预报
    b=f'https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.{cy:%Y%m%d}/{cy:%H}/atmos/gfs.t{cy:%H}z.pgrb2.0p25.f{fh:03d}'; ix=get(b+'.idx')
    if ix is None: log('no gfs',b); return None
    L=[x.split(':') for x in ix.decode().strip().split('\n')]; want=[]
    for k,x in enumerate(L):
        m=re.match(r'^(\d+) mb$',x[4]); e=int(L[k+1][1])-1 if k+1<len(L) else int(x[1])+4000000
        if (m and int(m.group(1)) in LV and x[3] in VR) or (x[3]=='PRMSL') or (x[3]=='HGT' and x[4]=='cloud ceiling') or (x[3] in('LCDC','MCDC','HCDC') and 'hour fcst' in x[5] and 'ave' not in x[5]): want.append((int(x[1]),e,x[3],x[4]))
    runs=[]
    for w in want:
        if runs and w[0]-runs[-1][1]<300000: runs[-1][1]=w[1]; runs[-1][2].append(w)
        else: runs.append([w[0],w[1],[w]])
    R={}
    def one(r):
        d=get(b,(r[0],r[1])); o=[]
        if d is None: return o
        for w in r[2]:
            g=ec.codes_new_from_message(d[w[0]-r[0]:w[1]-r[0]+1]); a=ec.codes_get_values(g).reshape(721,1440).astype(np.float32); ec.codes_release(g); o.append((w[2],w[3],a))
        return o
    with ThreadPoolExecutor(8) as ex:
        for o in ex.map(one,runs):
            for a,l,g in o: R[(a,l)]=g
    return R
def samp(g,y,x): y=(90-np.asarray(y))*4; x=(np.asarray(x)%360)*4; y0=np.clip(np.floor(y).astype(int),0,719); x0=np.floor(x).astype(int)%1440; fy=y-y0; fx=x-np.floor(x); x1=(x0+1)%1440; return g[y0,x0]*(1-fy)*(1-fx)+g[y0+1,x0]*fy*(1-fx)+g[y0,x1]*(1-fy)*fx+g[y0+1,x1]*fy*fx
step=300 if t[-1]-t[0]<4.5*3600 else 600; ts=np.arange(t[0],t[-1]+step,step); ts[-1]=min(ts[-1],t[-1]); sla=np.interp(ts,t,la); slo=np.interp(ts,t,lo)
hd=np.arctan2(np.gradient(slo)*np.cos(np.radians(sla)),np.gradient(sla)); OFF=[-200,-80,0,80,200]; cc=np.zeros((len(ts),len(OFF),len(LV)),np.float32); wt=np.zeros(len(ts),np.float32); pr={v:np.zeros((len(ts),len(LV)),np.float32) for v in ('TMP','UGRD','VGRD','HGT','RH')}; ms=np.zeros(len(ts),np.float32); lmh=np.zeros((len(ts),len(OFF),3),np.float32)
TZ={}      # 每个整点留一份气温、高度的粗网格，给卫星亮温换算云顶高度用
for h in range(int(t[0]//3600),int(t[-1]//3600)+2):
    w=np.clip(1-np.abs(ts/3600-h),0,1)
    if w.max()<=0: continue
    try: R=gfs(h*3600)
    except Exception as e: log('gfs error',h,traceback.format_exc()[-300:]); R=None
    if not R: continue
    TZ[h]=np.stack([np.stack([R.get(('TMP',f'{l} mb'),np.full((721,1440),np.nan,np.float32))[::2,::2],R.get(('HGT',f'{l} mb'),np.full((721,1440),np.nan,np.float32))[::2,::2]]) for l in LV])
    for k in np.nonzero(w)[0]:
        for o,km in enumerate(OFF):
            y=sla[k]-math.sin(hd[k])*km/111.2; x=slo[k]+math.cos(hd[k])*km/(111.3*max(.1,math.cos(math.radians(sla[k]))))      # 正的在右边
            for j,l in enumerate(LV):
                g=R.get(('TCDC',f'{l} mb'))
                if g is not None: cc[k,o,j]+=w[k]*samp(g,y,x)
            for j,n in enumerate(('LCDC','MCDC','HCDC')):
                g=next((R[q] for q in R if q[0]==n),None)
                if g is not None: lmh[k,o,j]+=w[k]*samp(g,y,x)
        for v in pr:
            for j,l in enumerate(LV):
                g=R.get((v,f'{l} mb'))
                if g is not None: pr[v][k,j]+=w[k]*samp(g,sla[k],slo[k])
        g=next((R[q] for q in R if q[0]=='PRMSL'),None)
        if g is not None: ms[k]+=w[k]*samp(g,sla[k],slo[k])
        wt[k]+=w[k]
    log('gfs',h%24,'fields',len(R))
ok=wt>0; 
for a in (cc,lmh): a[ok]/=wt[ok][:,None,None]
for v in pr: pr[v][ok]/=wt[ok][:,None]
ms[ok]/=wt[ok]
# ---------- 卫星 ----------
m=3.6; la0=max(-72,la.min()-m); la1=min(72.6,la.max()+m); q=m/math.cos(math.radians(min(68,np.abs(la).max()))); lo0=lo.min()-q; lo1=lo.max()+q; res=max(.04,(lo1-lo0)/1900,(la1-la0)/1100); W=int((lo1-lo0)/res); H=int((la1-la0)/res); gy=la1-(np.arange(H)+.5)*res; gx=lo0+(np.arange(W)+.5)*res; GX,GY=np.meshgrid(gx,gy); log('grid',H,W,res)
from scipy.spatial import cKDTree
tt=np.arange(t[0],t[-1]+60,60); ty=np.interp(tt,t,la); tx=np.interp(tt,t,lo); C=np.cos(np.radians(GY)); best=np.full((H,W),np.inf,np.float32); near=np.zeros((H,W),np.int32)
tr=cKDTree(np.c_[ty,tx*np.cos(np.radians(ty))]); 
for r in range(H): d,ii=tr.query(np.c_[np.full(W,gy[r]),gx*math.cos(math.radians(gy[r]))]); near[r]=ii; best[r]=d*111.2
fs=1200 if t[-1]-t[0]<4.6*3600 else 3600; fr=np.round(tt[near]/fs).astype(int); inb=best<420; top=np.zeros((H,W),np.float32); pb=np.zeros((H,W),np.uint8); src=np.zeros((H,W),np.uint8); vis=np.zeros((H,W),np.uint8)
NS={'s':'http://s3.amazonaws.com/doc/2006-03-01/'}
def ls(bk,pre):
    import xml.etree.ElementTree as ET
    d=get(f'https://{bk}.s3.amazonaws.com/?list-type=2&prefix={urllib.parse.quote(pre)}'); return [c.text for c in ET.fromstring(d).findall('s:Contents/s:Key',NS)] if d else []
import netCDF4 as nc
def dl(bk,k):
    p='tmp/'+k.split('/')[-1]; d=get(f'https://{bk}.s3.amazonaws.com/{k}',to=400)
    if d is None: return None
    open(p,'wb').write(d); return p
def zen(lon0): c=np.cos(np.radians(GY))*np.cos(np.radians(GX-lon0)); return np.degrees(np.arctan2(np.sin(np.arccos(np.clip(c,-1,1))),c-6378.137/42164.))
import pyproj
def geos(lon0,h,a,b,sweep):
    P=pyproj.Proj(proj='geos',h=h,lon_0=lon0,a=a,b=b,sweep=sweep); return lambda x,y: tuple(np.asarray(v)/h for v in P(x,y))
AH=geos(140.7,35785863.,6378137.,6356752.3,'y'); ZH=zen(140.7); ZG=zen(-137.0)
seen_vars=set()
def himawari(v,msk):
    for d in (0,600,-600,1200,-1200,1800,-1800):
        dt=D.datetime.fromtimestamp(v+d,D.timezone.utc); K=ls('noaa-himawari9',f'AHI-L2-FLDK-Clouds/{dt:%Y/%m/%d/%H%M}/')
        a=next((k for k in K if 'CHGT' in k),None); c=next((k for k in K if 'CMSK' in k),None)
        if a and c: break
    else: return False
    pa,pc=dl('noaa-himawari9',a),dl('noaa-himawari9',c)
    if not pa or not pc: return False
    x,y=AH(GX[msk],GY[msk]); col=np.round(np.asarray(x)/5.588799e-05+2749.5).astype(int); lin=np.round(2749.5-np.asarray(y)/5.588799e-05).astype(int); g=np.isfinite(x)&(col>=0)&(col<5500)&(lin>=0)&(lin<5500)
    with nc.Dataset(pa) as n:
        if 'a' not in seen_vars: log('CHGT',{k:(x_.shape,getattr(x_,'units','')) for k,x_ in n.variables.items()}); seen_vars.add('a')
        vn=next(k for k in n.variables if k.lower() in('cldtophght','cloud_top_height','cldtophgt') or ('hght' in k.lower() and 'top' in k.lower())); A=n.variables[vn]; z=np.ma.filled(A[:],np.nan).astype(np.float32); un=getattr(A,'units','m').lower()
        z=z/1000 if un.startswith('m') else z*.0003048 if un.startswith('f') else z
    with nc.Dataset(pc) as n:
        if 'c' not in seen_vars: log('CMSK',{k:(x_.shape,getattr(x_,'units','')) for k,x_ in n.variables.items()}); seen_vars.add('c')
        vn=next((k for k in n.variables if 'probab' in k.lower()),None)
        if vn: p=np.ma.filled(n.variables[vn][:],np.nan).astype(np.float32); p=p*100 if np.nanmax(p)<=1.01 else p
        else: mk=np.ma.filled(n.variables['CloudMask'][:],0).astype(np.float32); p=mk*33.3
    if z.shape[0]!=5500: log('shape?',z.shape)
    Z=np.zeros(g.shape,np.float32); Q=np.zeros(g.shape,np.float32); Z[g]=np.nan_to_num(z[lin[g],col[g]],nan=0); Q[g]=np.nan_to_num(p[lin[g],col[g]],nan=0); ii=np.nonzero(msk); top[ii]=Z; pb[ii]=np.clip(Q,0,100); src[ii[0][g],ii[1][g]]=1
    for q_ in (pa,pc): os.remove(q_)
    log('himawari',f'{dt:%m-%d %H:%M}',int(msk.sum()),'cloudy %.0f%%'%(100*np.mean(Q>50))); return True
def goes(v,msk):
    dt=D.datetime.fromtimestamp(v,D.timezone.utc)
    def pick(pr):
        K=ls('noaa-goes18',f'{pr}/{dt:%Y/%j/%H}/')+ls('noaa-goes18',f'{pr}/{dt-D.timedelta(hours=1):%Y/%j/%H}/'); b=None
        for k in K:
            m_=re.search(r'_s(\d{4})(\d{3})(\d{2})(\d{2})',k); tk=D.datetime.strptime(''.join(m_.groups()),'%Y%j%H%M').replace(tzinfo=D.timezone.utc).timestamp(); dd=abs(tk+300-v)
            if b is None or dd<b[0]: b=(dd,k)
        return b
    a=pick('ABI-L2-ACHA2KMF') or pick('ABI-L2-ACHAF'); c=pick('ABI-L2-ACMF')
    if not a or not c or a[0]>2400: return False
    pa,pc=dl('noaa-goes18',a[1]),dl('noaa-goes18',c[1])
    if not pa or not pc: return False
    Z=np.zeros(int(msk.sum()),np.float32); Q=Z.copy()
    for p,nm in ((pa,'HT'),(pc,'mask')):
        with nc.Dataset(p) as n:
            if nm not in seen_vars: log(nm,{k:x_.shape for k,x_ in n.variables.items() if x_.ndim>1}); seen_vars.add(nm)
            pj=n.variables['goes_imager_projection']; G=geos(float(pj.longitude_of_projection_origin),float(pj.perspective_point_height),float(pj.semi_major_axis),float(pj.semi_minor_axis),'x'); x,y=G(GX[msk],GY[msk]); X=n.variables['x'][:]; Y=n.variables['y'][:]; col=np.round((x-X[0])/(X[1]-X[0])); lin=np.round((y-Y[0])/(Y[1]-Y[0])); g=np.isfinite(col)&np.isfinite(lin)&(col>=0)&(col<len(X))&(lin>=0)&(lin<len(Y)); col=np.where(g,col,0).astype(int); lin=np.where(g,lin,0).astype(int)
            if nm=='HT': A=np.ma.filled(n.variables['HT'][:],0).astype(np.float32); Z[g]=A[lin[g],col[g]]/1000
            else:
                vn='Cloud_Probabilities' if 'Cloud_Probabilities' in n.variables else 'ACM' if 'ACM' in n.variables else 'BCM'; A=np.ma.filled(n.variables[vn][:],0).astype(np.float32); A=A*100 if vn=='Cloud_Probabilities' else A*33.3 if vn=='ACM' else A*100; Q[g]=A[lin[g],col[g]]
    ii=np.nonzero(msk); top[ii]=Z; pb[ii]=np.clip(Q,0,100); src[ii]=2
    for q_ in (pa,pc): os.remove(q_)
    log('goes18',a[1].split('/')[-1][:60],int(msk.sum()),'cloudy %.0f%%'%(100*np.mean(Q>50))); return True
def gmgsi(v,msk):
    dt=D.datetime.fromtimestamp(round(v/3600)*3600,D.timezone.utc); o={}
    for nm in ('GMGSI_LW','GMGSI_VIS'):
        K=ls('noaa-gmgsi-pds',f'{nm}/{dt:%Y/%m/%d/%H}/')
        if not K: log('no',nm,dt); continue
        p=dl('noaa-gmgsi-pds',K[0]); 
        with nc.Dataset(p) as n:
            if nm not in seen_vars: log(nm,K[:2],{k:(x_.shape,getattr(x_,'units','')) for k,x_ in n.variables.items()}); seen_vars.add(nm)
            A=np.ma.filled(n.variables['data'][:],0).squeeze().astype(np.float32); LA=np.ma.filled(n.variables['lat'][:],np.nan); LO=np.ma.filled(n.variables['lon'][:],np.nan)
        os.remove(p); LA=LA[:,LA.shape[1]//2] if LA.ndim==2 else LA; LO=LO[LO.shape[0]//2] if LO.ndim==2 else LO; LO=np.degrees(np.unwrap(np.radians(LO))); o[nm]=(A,LA,LO)
    if 'GMGSI_LW' not in o: return False
    A,LA,LO=o['GMGSI_LW']; y,x=GY[msk],GX[msk]; r=np.interp(y,LA[::-1],np.arange(len(LA))[::-1]) if LA[0]>LA[-1] else np.interp(y,LA,np.arange(len(LA))); xx=LO[0]+(x-LO[0])%360 if LO[1]>LO[0] else x; c=np.interp(xx,LO,np.arange(len(LO))) if LO[1]>LO[0] else np.interp(xx,LO[::-1],np.arange(len(LO))[::-1]); r=np.clip(np.round(r).astype(int),0,len(LA)-1); c=np.clip(np.round(c).astype(int),0,len(LO)-1); B=A[r,c]; Tb=np.where(B<=176,330-B/2,418-B)
    h=min(TZ,key=lambda q_:abs(q_*3600-v)) if TZ else None; z=np.zeros(len(Tb),np.float32); q=np.zeros(len(Tb),np.float32)
    if h is not None:
        g=TZ[h]; yi=np.clip(np.round((90-y)*2).astype(int),0,360); xi=np.round((x%360)*2).astype(int)%720; T=g[:,0][:,yi,xi]; Zh=g[:,1][:,yi,xi]; j=(T<Tb[None]).argmax(0); nev=~(T<Tb[None]).any(0); j=np.where(nev,T.shape[0]-1,j); z=np.where(j>0,Zh[j,np.arange(len(j))],0)/1000; base=T[np.minimum(5,T.shape[0]-1)]; q=np.clip((base-Tb)*7,0,100); q=np.where(z<1.2,0,q)
    if 'GMGSI_VIS' in o: A2,_,_=o['GMGSI_VIS']; vis[np.nonzero(msk)]=A2[r,c] if A2.shape==A.shape else 0
    ii=np.nonzero(msk); top[ii]=z; pb[ii]=np.clip(q,0,100); src[ii]=3; log('gmgsi',dt,int(msk.sum()),'cloudy %.0f%%'%(100*np.mean(q>50))); return True
for v in np.unique(fr[inb]):
    M=inb&(fr==v); mh=M&(ZH<68); mg=M&~mh&(ZG<68); mr=M&~mh&~mg
    for nm,fn,mk in (('h',himawari,mh),('g',goes,mg),('m',gmgsi,mr)):
        if not mk.any(): continue
        try: r=fn(float(v*fs),mk)
        except Exception as e: log(nm,'error',traceback.format_exc()[-500:]); r=False
        if not r and nm!='m':
            try: gmgsi(float(v*fs),mk)
            except Exception as e: log('gmgsi error',traceback.format_exc()[-300:])
np.savez_compressed(f'out/sky/{key}.npz',top=np.clip(top*12,0,255).astype(np.uint8),pb=pb,src=src,vis=vis,la1=la1,lo0=lo0,res=res,ts=ts,sla=sla.astype(np.float32),slo=slo.astype(np.float32),lv=np.array(LV),off=np.array(OFF),cc=np.clip(cc,0,100).astype(np.uint8),lmh=np.clip(lmh,0,100).astype(np.uint8),tmp=pr['TMP'].astype(np.float32),u=pr['UGRD'].astype(np.float32),v=pr['VGRD'].astype(np.float32),hgt=pr['HGT'].astype(np.float32),rh=np.clip(pr['RH'],0,100).astype(np.uint8),msl=ms)
log('saved',os.path.getsize(f'out/sky/{key}.npz'))
