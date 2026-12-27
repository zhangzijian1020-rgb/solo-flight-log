import sys; sys.path.insert(0,'/home/claude/acx')
from asm import load, T
from preview import render
import numpy as np, re, json
EX0=re.compile(r'gear|wheel|tyre|tire|\brim|rim[lr]h|axle|strut|link|brake|mlg|mgl|mgr|nlg|bogie|light|lamp|beacon|strobe|^nav|ww$|ngww|lhww|rhww|geardoor|gdmid|gdouter|mgdouter|cabin|interior|seat|cockpit|pilot|yoke|glare|instrument|shadow|flare|tubing|tug|pushback|wiper|taxi|landing|beam|spot|hinge|brace|support|damper|lock|antenn|logo|cone-|lightcone|vortex|contrail|smoke|fire|arm\d|scissor|torsion|actuator|marker|aeromoca|comissar',re.I)
KEEPWIN=re.compile(r'cockpit.?(win|frame|glass)|windshield|windscreen',re.I)
class _EX:
    def search(self,n): return None if KEEPWIN.search(n) else EX0.search(n)
EX=_EX()
def raw(name,files,size=(1000,620)):
    objs=[]
    for f,M in files: objs+=load(f,M,tag=f.split('/')[-1])
    V=[];F=[];P=[];off=0; kept=[]; drop=[]
    for i,(n,v,t,tag) in enumerate(objs):
        if EX.search(n): drop.append((n,len(t))); continue
        V.append(v);F.append(t+off);P+= [i%11]*len(t); off+=len(v); kept.append((n,len(t)))
    V=np.vstack(V);F=np.vstack(F);P=np.array(P)
    print(name,"kept",len(kept),"tris",len(F),"bbox",V.min(0).round(1),V.max(0).round(1),"dropped tris",sum(d[1] for d in drop))
    render(V,F,P,f'out/{name}_raw.png',*size)
    return kept
def a321(fus="Models/a321.fuselage.ac",hx=36.8212207,vx=34.9235728):
    A="A320-family/"; W=T(x=15.28,z=-1.06019); out=[(A+fus,np.eye(4)),(A+"Models/Wings/a320.wings.ac",W),(A+"Models/Wings/a320.winglets.ac",W),
        (A+"Models/a320.hstab.ac",T(x=hx)),(A+"Models/a320.vstab.ac",T(x=vx))]
    for sg,side in ((-1,"left"),(1,"right")):
        E=W@T(x=-1.38,y=sg*5.755,z=-1.0170087,h=-sg*1)@T(p=2.2)
        out+=[(A+"Engines/Models/cfm56.ac",E@T(x=0.941)),(A+"Engines/Models/a320.nacelle.cfm.ac",E),(A+"Engines/Models/a320.pylon.cfm.%s.ac"%side,E)]
    return out
if __name__=="__main__":
    I=np.eye(4)
    sets={
     "b77w":[("777/Models/777-300ER.ac",I)],
     "b772":[("777/Models/777-200.ac",I)],
     "b788":[("787-8/Models/787-8.ac",I)],
     "b789":[("787-9/Models/787-9.ac",I)],
     "a359":[("A350XWB/Models/A350XWB-900.ac",I)],
     "a333":[("A330-300-Prestes/Models/A330-300.ac",I)],
     "a321":a321(),
    }
    for k in sys.argv[1:]:
        kept=raw(k,sets[k])
        big=sorted(kept,key=lambda x:-x[1])[:40]
        print("  ",", ".join(f"{n}:{c}" for n,c in big))
