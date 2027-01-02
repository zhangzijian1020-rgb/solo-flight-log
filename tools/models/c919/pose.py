"""C919 机头：用真机照片反推。先按中国商飞手册里的尺寸（全长、发动机、尾翼位置）求出每张照片的拍摄角度，再用照片上的轮廓和窗角求机头外形。
机体坐标：d = 离机头（米，向后为正），y = 相对机身上半圆圆心的高度，z = 右侧为正。"""
import sys,gzip,struct,json,numpy as np; sys.path.insert(0,'/home/claude/acx2')
from scipy.optimize import least_squares
def model():
    b=gzip.open('/home/claude/acx2/models/c919.bin.gz').read(); n=struct.unpack('<I',b[4:8])[0]; h=json.loads(b[8:8+n]); o=8+n; nv=h['nv']; q=np.frombuffer(b,'<i2',nv*3,o).reshape(-1,3).astype(float); lo,hi=np.array(h['lo']),np.array(h['hi']); V=lo+(q+32767)*(hi-lo)/65534; o+=nv*6; o+=(4-o%4)%4; o+=nv*3; o+=(4-o%4)%4; p=np.frombuffer(b,np.uint8,nv,o); return h,np.c_[h['L']/2-V[:,0],V[:,1],V[:,2]],p
def rot(w):
    t=np.linalg.norm(w); 
    if t<1e-12: return np.eye(3)
    k=w/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def cam(p,X):
    """p = 旋转3, 距离 D(米), 比例 s(像素/米), tu, tv。机体 (d,y,z) → (前=-d, 上=y, 右=z)"""
    R=rot(p[:3]); Q=np.c_[-X[:,0]-BASE,X[:,1],X[:,2]]@R.T; k=p[3]/(p[3]-Q[:,2]); return np.c_[p[5]+p[4]*Q[:,0]*k,p[6]-p[4]*Q[:,1]*k]
BASE=-19.45      # 转动中心放在机身中部
def solve(F,p0,w=None,fixD=None):
    X=np.array([f[0] for f in F],float); U=np.array([f[1] for f in F],float); W=np.array([f[2] if len(f)>2 else 1. for f in F])
    def r(p):
        q=p.copy(); 
        if fixD: q[3]=fixD
        return ((cam(q,X)-U)*W[:,None]).ravel()
    s=least_squares(r,p0,x_scale=[.1,.1,.1,100,1,10,10]); q=s.x.copy(); 
    if fixD: q[3]=fixD
    return q,cam(q,X)-U
if __name__=='__main__':
    h,V,p=model(); hs=V[p==2]; i=np.argmax(hs[:,2]); t=hs[hs[:,2]>hs[:,2].max()-.15]; print('tail tip',t.min(0).round(2),t.max(0).round(2)); f=V[p==3]; t=f[f[:,1]>f[:,1].max()-.12]; print('fin tip',t.min(0).round(2),t.max(0).round(2)); e=V[(p==11)&(V[:,2]>4)&(V[:,0]<14)]; print('lip',e.min(0).round(2),e.max(0).round(2)); b=V[(p==0)&(V[:,0]>34)]; print('tail cone',b[np.argmax(b[:,0])].round(2))
