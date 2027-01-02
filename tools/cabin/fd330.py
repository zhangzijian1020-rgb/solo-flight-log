"""把 A330 驾驶舱（主模型 + 各块面板）合成一份：每个物体的世界坐标（FlightGear 坐标：x 朝后、y 朝右、z 朝上）、贴图的绝对路径、材质"""
import sys; sys.path.insert(0,'/home/claude/acx')
import ac3d, numpy as np, pickle, collections, os, math, xml.etree.ElementTree as ET
R='/home/claude/jmaverick16/airbus_a330/'
def rp(p,b):
    p=p.strip(); return R+p[len('Aircraft/Airbus_A330/'):] if p.startswith('Aircraft/Airbus_A330/') else os.path.normpath(os.path.join(b,p))
def num(o,k):
    v=o.find(k) if o is not None else None; return float(v.text) if v is not None and v.text else 0.
def rot(ax,d):
    a=math.radians(d); c,s=math.cos(a),math.sin(a); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def mat(e):
    o=e.find('offsets'); M=rot('z',num(o,'heading-deg'))@rot('x',num(o,'roll-deg'))@rot('y',num(o,'pitch-deg')); return M,np.array([num(o,'x-m'),num(o,'y-m'),num(o,'z-m')])
OUT=[]; MATS=[]
def load(ac,M,T,tag):
    root,mats=ac3d.parse(ac); k=len(MATS); MATS.extend(mats); d=os.path.dirname(ac)
    for o,wv in ac3d.walk(root):
        if wv is None or not o.surfs: continue
        v=np.stack([wv[:,0],-wv[:,2],wv[:,1]],1)@M.T+T
        t=os.path.normpath(os.path.join(d,o.tex)) if o.tex else ''
        if t and not os.path.exists(t): print('missing texture',tag,o.name,o.tex); t=''
        OUT.append((o.name,tag,t,v,[(f,m+k,r) for f,m,r in o.surfs],o.crease))
def model(f,M,T,tag):
    t=ET.parse(f).getroot(); b=os.path.dirname(f); M1,T1=mat(t); M2=M@M1; T2=M@T1+T
    p=t.find('path')
    if p is not None: load(rp(p.text,b),M2,T2,tag)
    for m in t.findall('model'):
        s=rp(m.find('path').text,b); M3,T3=mat(m); model(s,M2@M3,M2@T3+T2,os.path.basename(s)[:-4])
if __name__=='__main__':
    model(R+'Models/FlightDeck/a330.flightdeck.xml',np.eye(3),np.zeros(3),'main')
    pickle.dump((OUT,MATS),open('/tmp/fd330.pkl','wb'))
    a=np.vstack([x[3] for x in OUT]); print('extent',a.min(0),a.max(0),len(OUT))
    print(collections.Counter(x[1] for x in OUT)); print(collections.Counter(os.path.relpath(x[2],R) if x[2] else '' for x in OUT).most_common(90))
    for x in OUT:
        if x[1]!='main': print(x[1],x[0],os.path.basename(x[2]),np.round(x[3].min(0),3),np.round(x[3].max(0),3),len(x[4]))
