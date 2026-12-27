import numpy as np
from collections import defaultdict
def weld(v,t,eps=1e-4):
    q=np.round(v/eps).astype(np.int64); _,idx,inv=np.unique(q,axis=0,return_index=True,return_inverse=True)
    inv=inv.reshape(-1); return v[idx],inv[t]
def loops(v,t):
    """boundary loops of a triangle mesh (after welding). returns list of vertex-index arrays"""
    E=defaultdict(int); D={}
    for a,b,c in t:
        for x,y in ((a,b),(b,c),(c,a)):
            k=(min(x,y),max(x,y)); E[k]+=1; D[(x,y)]=1
    bd=[k for k,n in E.items() if n==1]
    nxt=defaultdict(list)
    for x,y in bd:
        # orient using directed edge present in mesh: boundary edge (x,y) directed as in triangle
        if (x,y) in D: nxt[x].append(y)
        else: nxt[y].append(x)
    used=set(); out=[]
    for s in list(nxt.keys()):
        if s in used: continue
        lp=[s]; used.add(s); cur=s
        for _ in range(100000):
            ns=[n for n in nxt[cur] if n not in used]
            if not ns:
                break
            cur=ns[0]; used.add(cur); lp.append(cur)
        if len(lp)>=3: out.append(np.array(lp))
    return out
