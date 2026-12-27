import re, numpy as np
class Obj:
    __slots__=("name","kind","verts","surfs","kids","loc","rot","tex","mats","crease","parent","path")
    def __init__(s):
        s.name="";s.kind="";s.verts=None;s.surfs=[];s.kids=[];s.loc=np.zeros(3);s.rot=None;s.tex="";s.crease=None;s.parent=None;s.path=""
def parse(fn):
    toks=open(fn,"r",encoding="latin-1").read().splitlines()
    i=0; mats=[]
    while i<len(toks) and not toks[i].startswith("OBJECT"):
        L=toks[i]
        if L.startswith("MATERIAL"):
            m=re.match(r'MATERIAL\s+"([^"]*)"\s+rgb\s+(\S+)\s+(\S+)\s+(\S+).*?trans\s+(\S+)',L)
            if m: mats.append((m.group(1),float(m.group(2)),float(m.group(3)),float(m.group(4)),float(m.group(5))))
            else: mats.append(("?",.8,.8,.8,0))
        i+=1
    def read_obj():
        nonlocal i
        o=Obj(); o.kind=toks[i].split()[1]; i+=1
        nk=0
        while i<len(toks):
            L=toks[i].strip(); 
            if not L: i+=1; continue
            k=L.split(None,1)[0]
            if k=="name": o.name=L[5:].strip().strip('"'); i+=1
            elif k=="data":
                n=int(L.split()[1]); i+=1
                # data may span lines; consume characters
                got=0
                while got<n and i<len(toks):
                    got+=len(toks[i])+1; i+=1
            elif k=="texture": o.tex=L.split(None,1)[1].strip('"'); i+=1
            elif k=="loc": o.loc=np.array([float(v) for v in L.split()[1:4]]); i+=1
            elif k=="rot": o.rot=np.array([float(v) for v in L.split()[1:10]]).reshape(3,3); i+=1
            elif k=="crease": o.crease=float(L.split()[1]); i+=1
            elif k=="numvert":
                n=int(L.split()[1]); i+=1
                o.verts=np.array([[float(v) for v in toks[i+j].split()[:3]] for j in range(n)]) if n else np.zeros((0,3)); i+=n
            elif k=="numsurf":
                n=int(L.split()[1]); i+=1
                for _ in range(n):
                    flags=0; mat=0; refs=[]
                    while True:
                        L2=toks[i].strip(); i+=1
                        if L2.startswith("SURF"): flags=int(L2.split()[1].lower(),0) if L2.split()[1][:2].lower()=="0x" else int(L2.split()[1])
                        elif L2.startswith("mat"): mat=int(L2.split()[1])
                        elif L2.startswith("refs"):
                            nr=int(L2.split()[1])
                            for j in range(nr):
                                p=toks[i+j].split(); refs.append((int(p[0]),float(p[1]) if len(p)>1 else 0,float(p[2]) if len(p)>2 else 0))
                            i+=nr; break
                    o.surfs.append((flags,mat,refs))
            elif k=="kids":
                nk=int(L.split()[1]); i+=1
                for _ in range(nk):
                    while not toks[i].startswith("OBJECT"): i+=1
                    c=read_obj(); c.parent=o; o.kids.append(c)
                return o
            else: i+=1
        return o
    root=read_obj()
    return root,mats
def walk(o,M=None,T=None,path=""):
    """yield (obj, world_vertices)"""
    if M is None: M=np.eye(3); T=np.zeros(3)
    R=o.rot.T if o.rot is not None else np.eye(3)   # v' = rot^T v + loc  (row-vector convention)
    M2=M@R; T2=M@o.loc+T
    o.path=path+"/"+o.name
    wv=(o.verts@M2.T+T2) if o.verts is not None and len(o.verts) else None
    yield o,wv
    for c in o.kids: yield from walk(c,M2,T2,o.path)
