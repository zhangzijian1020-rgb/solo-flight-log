"""真实的云：卫星看到的云顶高度和云量（做成一张小图，R=云顶/16 公里，G=有云的可能），加上当天大气资料里分层的云、机场报告里的云底，
   沿航迹每隔一会儿算出：飞机下面那层云的底和顶、上面那层云多高多厚、阳光被挡掉多少、飞机是不是正在云里、能见度。"""
import sys,pickle; sys.path.insert(0,'/home/claude/real')
from build import *; import wx
from scipy.ndimage import gaussian_filter,uniform_filter
from PIL import Image
SER=pickle.load(open('/tmp/series.pkl','rb')); OUT='/home/claude/stand_src/override/data/real/sky/'; os.makedirs(OUT,exist_ok=True)
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def layers(zz,cc,thr=12):
    """一列分层云量 → [(底, 顶, 几成)]"""
    L=[]; i=0; n=len(zz); e=np.r_[max(0,zz[0]-.15),(zz[:-1]+zz[1:])/2,zz[-1]+.5]
    while i<n:
        if cc[i]>=thr:
            j=i
            while j+1<n and cc[j+1]>=thr and not(cc[j+1]>cc[j]*1.8+8 and cc[i:j+1].max()>cc[j]*1.8+8): j+=1
            w=cc[i:j+1]; m=float(w.max()); k=np.nonzero(w>=m*.35)[0]; L.append([float(e[i+k[0]]),float(e[i+k[-1]+1]),m/100]); i=j+1
        else: i+=1
    return [l for l in L if l[1]-l[0]>.05]
def one(k):
    f=BY[k]; z=np.load('/home/claude/fdjob/out/sky/'+k.replace('|','_')+'.npz'); t,la,lo,h,rec,inf=SER[k]; h=h*3.048e-4; up,dn=inf[0]['toff'],inf[-1]['tdn']
    top=z['top'].astype(np.float32)/12.; pb=z['pb'].astype(np.float32)/100; src=z['src']; pb=np.where((src==2)&(z['top']>2),1.,pb) if (src==2).any() and pb[src==2].max()<.02 else pb; H,W=top.shape; res=float(z['res']); la1,lo0=float(z['la1']),float(z['lo0'])
    # 全球拼图（8 公里）推出来的云顶偏粗，先抹一点；没有数据的地方当没有云
    pb=np.where(src>0,pb,0); top=np.where(pb>.15,top,0); w=gaussian_filter(pb,.6); tw=gaussian_filter(top*pb,.6)/np.maximum(.02,gaussian_filter(pb,.6)); b3=gaussian_filter(pb,2.5); tb=gaussian_filter(top*pb,2.5)/np.maximum(1e-4,b3); tw=np.where(w>.05,np.clip(tw,.25,15.9),np.where(b3>1e-3,np.clip(tb,.25,15.9),0)); pr=np.clip(w,0,1)
    def at_(A,y,x): i=np.clip((la1-y)/res-.5,0,H-1.001); j=np.clip((x-lo0)/res-.5,0,W-1.001); i0,j0=int(i),int(j); a,b=i-i0,j-j0; return A[i0,j0]*(1-a)*(1-b)+A[i0+1,j0]*a*(1-b)+A[i0,j0+1]*(1-a)*b+A[i0+1,j0+1]*a*b
    lon=lo.copy(); 
    while lon.mean()<lo0: lon=lon+360
    while lon.mean()>lo0+W*res: lon=lon-360
    ts=z['ts'].astype(float); hg=z['hgt']/1000.; cc=z['cc'].astype(np.float32); D_=t[-1]-t[0]
    # 取样时刻：爬升、下降时密，平飞时疏
    T=[t[0]]; 
    while T[-1]<t[-1]-20:
        x=T[-1]; hh=np.interp(x,t,h); v=abs(np.interp(x+30,t,h)-np.interp(x-30,t,h)); T.append(x+(25 if hh<3 else 45 if v>.12 else min(240,max(90,D_/110))))
    T[-1]=t[-1]; T=np.array(T); mt=[(up,wx.near(k+' dep',up),f['pa']),(dn,wx.near(k+' arr',dn),f['pb'])]
    if f.get('via'): v_=STOP[f['via']]; mt+=[(inf[0]['tdn'],wx.near(k+' via',inf[0]['tdn']),v_[1]),(inf[1]['toff'],wx.near(k+' via',inf[1]['toff']),v_[1])]
    yy,xx=np.mgrid[0:H,0:W]; rows=[]
    for x in T:
        y0,x0,h0=np.interp(x,t,la),np.interp(x,t,lon),float(np.interp(x,t,h)); j=int(np.clip(np.searchsorted(ts,x)-1,0,len(ts)-2)); u=float(np.clip((x-ts[j])/(ts[j+1]-ts[j]),0,1)); zz=hg[j]*(1-u)+hg[j+1]*u; col=(cc[j]*(1-u)+cc[j+1]*u); c0=col[1]*.25+col[2]*.5+col[3]*.25; ok=zz>.02; el=0.
        m=None; 
        for a,r,p in mt:
            if r and dist((y0,x0),p)<70 and abs(x-a)<1500 and (m is None or abs(x-a)<abs(x-m[0])): m=(a,r,p)
        L=layers(zz[ok],c0[ok]) if ok.any() else []
        e0=0.
        if m: e0=min(EL.get(f['a'] if m[2]==f['pa'] else f['b'] if m[2]==f['pb'] else f['via'],0),9000)*3.048e-4
        if m:       # 机场附近：三公里以下的云照机场报告
            r=m[1]; wq=1-ss(25,70,dist((y0,x0),m[2])); G_=[l for l in L if l[0]<e0+2.6 and l[1]<e0+4.5]; L=[l for l in L if l not in G_]; N_=[]
            for c,hf,ty in r['cl']:
                b=e0+hf*3.048e-4
                if hf>12000: N_.append([b,b+.6,c]); continue
                th=.45 if c<.3 else .8 if c<.6 else .7
                g=[l for l in G_ if l[0]-.9<b<l[1]+.5]
                if g and c>.3: th=max(.35,min(3.5,g[0][1]-b))
                if ty=='CB': th=7.
                if ty=='TCU': th=3.
                if N_ and b<N_[-1][1]+.15 and hf<12000: N_[-1]=[N_[-1][0],max(N_[-1][1],b+th),max(N_[-1][2],c)] if c>.3 or N_[-1][2]>.3 else N_[-1]; continue
                N_.append([b,b+th,c])
            if wq<1: N_=[[a_,b_,c_*wq] for a_,b_,c_ in N_]+[[a_,b_,c_*(1-wq)] for a_,b_,c_ in G_]
            L=[l for l in N_ if l[2]>.03]+L
        # 卫星：飞机正上下方十几公里
        sp=float(np.mean([at_(pr,y0+a*.09,x0+b*.09) for a in(-1,0,1) for b in(-1,0,1)])); stp=[at_(tw,y0+a*.09,x0+b*.09) for a in(-1,0,1) for b in(-1,0,1)]; stp=[q for q in stp if q>.2]; st=float(np.median(stp)) if stp else 0
        L.sort(key=lambda l:l[0])
        if sp>.35 and st>.3:
            near=[l for l in L if l[0]-1.3<st<l[1]+1.6]
            if near: l=near[-1]; l[1]=max(l[0]+.15,.35*l[1]+.65*st); l[2]=max(l[2],sp*.9) if not(m and l[1]<e0+4.5) else l[2]
            else: L.append([max(.1,st-(.5 if st<4 else .9)),st,sp])
            L=[l for l in L if l[0]<st+1.2]
        elif sp<.12:       # 卫星说这里没云：大气资料里的云大多不可信，机场报告的留着
            L=[[a,b,c*(1. if m and b<e0+4.5 else .25)] for a,b,c in L]; L=[l for l in L if l[2]>.05]
        L.sort(key=lambda l:l[0])
        # 哪一层画成有厚度的云：飞机下面最上头那层；没有就是正在穿的、或者头顶不远的低云。再往上的画成天上的一层
        fog=0.; tr=1.; vol=None; upl=None; lk=lambda a,b: (b-a)*(3.2 if b<6.5 else 1.5 if b<9 else .55)
        bel=[l for l in L if l[1]<=h0+.05]; ins=[l for l in L if l[0]<h0+.05 and l[1]>h0+.05]; abv=[l for l in L if l[0]>=h0+.05]
        for a,b,c in ins: fog=max(fog,c*ss(a,a+.12,h0)*(1-ss(b-.10,b,h0))); tr*=1-c*(1-math.exp(-lk(a,b)*(b-h0)/max(.1,b-a)))
        for a,b,c in abv: tr*=1-c*(1-math.exp(-lk(a,b)))
        if ins and (ins[0][2]>.3 or not bel): vol=ins[0]
        elif [l for l in bel if l[2]>.12]: vol=[l for l in bel if l[2]>.12][-1]
        elif bel: vol=bel[-1]
        elif abv and abv[0][0]-h0<2.6 and abv[0][0]<4.5: vol=abv[0]
        for l in abv+ins:
            if l is vol: continue
            w_=l[2]*(1-math.exp(-lk(l[0],l[1])))
            if upl is None or w_>upl[4]*1.4: upl=[max(l[0],h0+.35),l[1],l[2],1-math.exp(-lk(l[0],l[1])),w_]
        vt=vol[1] if vol else h0
        split=(vt+upl[0])/2 if upl and upl[0]>vt+.3 else max(vt+1.5,h0+.6)
        # 下面那层画多高：看四周一百多公里内卫星云顶的范围
        dy=(la1-(yy+.5)*res-y0)*111.2; dx=(lo0+(xx+.5)*res-x0)*111.3*math.cos(math.radians(y0)); q=dy*dy+dx*dx<150**2; tt=tw[q]; pp=pr[q]; s=(pp>.3)&(tt<split)&(tt>.3)
        lo_,hi_=np.percentile(tt[s],[6,96]) if s.sum()>12 else (0,0); fr=float((pp*(tt<split)).mean()) if len(pp) else 0; hid=float(((tt>=split)&(pp>.3)).mean()) if len(pp) else 0
        if vol: thk=max(.3,min(3.2,vol[1]-vol[0])); t2=vol[1]; c2=vol[2]
        else: thk=.5; t2=1.6+e0; c2=0.
        if s.sum()<=12: lo_,hi_=t2,t2
        b1=max(e0+.12,min(lo_,t2)-thk); t1=min(split,max(hi_,t2))+.2
        if m and vol and vol[0]<e0+3: b1=max(b1,min(vol[0],t1-.3))
        vis=99.; rain=0
        if m:
            vv=(m[1].get('vis') or 10000)/1000; vis=vv if vv<9.5 else 99.; wxs=' '.join(m[1]['wx']); rain=1 if any(q_ in wxs for q_ in('RA','DZ')) else 2 if 'SN' in wxs else 0
        rows.append([round(x-t[0]),b1,t1,thk,split,t2,c2,upl[0] if upl else max(h0+1,11.5),upl[3] if upl else .0,upl[2] if upl else 0.,tr,fog,vis,rain,fr,hid])
    R=np.array(rows,float)
    g=lambda a,d:[round(float(v),d) if d else int(round(v)) for v in a]
    J=dict(la1=round(la1,4),lo0=round(lo0,4),res=res,w=W,h=H,t=g(R[:,0],0),b=g(R[:,1],2),p=g(R[:,2],2),k=g(R[:,3],2),s=g(R[:,4],2),t2=g(R[:,5],2),c2=g(R[:,6],2),u=g(R[:,7],1),uo=g(R[:,8],2),uc=g(R[:,9],2),tr=g(R[:,10],2),fg=g(R[:,11],2),vs=g(R[:,12],1),rn=g(R[:,13],0))
    im=np.zeros((H,W,3),np.uint8); im[...,0]=np.clip(np.round(tw*16),0,255); im[...,1]=np.clip(np.round(pr*255),0,255); im[...,1]=np.where(im[...,1]>249,255,im[...,1]&0xFC); im[...,2]=(src>0)*255
    nm=k.replace('|','-'); Image.fromarray(im).save(OUT+nm+'.webp',lossless=True,quality=100,method=6); js=json.dumps(J,separators=(',',':')); open(OUT+nm+'.json','w').write(js); return R,len(js),os.path.getsize(OUT+nm+'.webp'),(W,H)
if __name__=='__main__':
    tot=0; K=sys.argv[1:] or [f['k'] for f in F]
    for k in K:
        R,a,b,wh=one(k); tot+=a+b; i=np.linspace(0,len(R)-1,9).astype(int); print('%-17s n=%3d json %5d 图 %6d %s | 云中 %2d%% 透光 %s'%(k,len(R),a,b,wh,100*(R[:,11]>.5).mean(),' '.join('%.1f'%v for v in R[i,10])))
    print('合计',tot)
