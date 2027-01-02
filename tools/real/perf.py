"""按真实的高度、速度、气温和日志上写的人数，算发动机此刻大概在什么状态。
   力的平衡：推力 = 阻力 + 爬升 + 加速；再用两种发动机公开的几组读数（手册里的巡航 N1、别人拍到的仪表）定住换算关系。货物没有记录，按没有货算。"""
import numpy as np
G0=9.80665
def atm(h_ft):
    h=np.asarray(h_ft,float)*.3048; T=np.where(h<11000,288.15-.0065*h,216.65); p=np.where(h<11000,101325*(1-.0065*h/288.15)**5.25588,22632.06*np.exp(-(h-11000)/6341.6)); return T,p
def cas(M,p): q=p*((1+.2*M*M)**3.5-1); return 661.4786*np.sqrt(5*((q/101325+1)**(2/7)-1))
AC={'A330':dict(S=361.6,cd0=.0150,k=.0385,mc=.845,oew=122200.,idle=.030),'A321N':dict(S=122.6,cd0=.0212,k=.0352,mc=.815,oew=50800.,idle=.035)}
def drag(ac,m,M,p,flap=0):
    a=AC[ac]; q=.7*p*M*M; cl=m*G0/(q*a['S']); w=np.where(M>a['mc']-.085,22*np.maximum(0,M-(a['mc']-.085))**4,0); cd=a['cd0']+a['k']*cl**2+w+flap*.9; return q*a['S']*cd,cl
I=np.interp
def trent(F,M,T,p):
    """一台 Trent 772B：混合排气，推力由尾喷口压力比决定，反过来就知道 EPR"""
    A=2.55; V0=M*np.sqrt(1.4*287.05*T); ram=(1+.2*M*M)**3.5; e=np.linspace(.96,1.85,90)[:,None]; npr=np.maximum(1.0001,e*ram); Tt2=T*(1+.2*M*M); ch=npr>1.893; fg=np.where(ch,1.268*npr-1,7*(npr**(1/3.5)-1)); Tt8=Tt2*(1+.34*(np.maximum(e,1)-1)**.55+.10); fl=np.where(ch,1,np.sqrt(np.maximum(0,(npr**(-2/1.4)-npr**(-2.4/1.4))/.0670))); W=.0404*A*npr*p/np.sqrt(Tt8)*np.minimum(1,fl); Fn=A*p*fg-W*V0
    epr=np.array([I(f,np.maximum.accumulate(Fn[:,i]),e[:,0]) for i,f in enumerate(F)]); th=Tt2/288.15; s=np.sqrt(th)
    n1=I(epr,[.97,1.0,1.05,1.1,1.2,1.3,1.4,1.465,1.5,1.6,1.76],[24,31,43,53,66.5,76.5,83.9,86.3,87.9,92.6,98.6])*s; n3=I(epr,[.97,1.0,1.05,1.1,1.2,1.3,1.4,1.5,1.6,1.76],[62,66,71.5,76,84,90,94.3,96.9,99.2,101.5])*s; n2=I(epr,[.97,1.0,1.1,1.2,1.3,1.4,1.5,1.6,1.76],[50,55,68,77,84,89.5,93,96,99])*s; egt=I(epr,[.97,1.0,1.1,1.2,1.3,1.4,1.5,1.6,1.76],[640,665,750,848,945,1030,1072,1097,1128])*th**.8-273.15
    ff=np.maximum(10.4e-6*(1+M)*np.sqrt(T/288.15)*np.maximum(F,0)*3600,330+130*p/101325); return dict(epr=epr,n1=n1,n2=n2,n3=n3,egt=egt,ff=ff)
def leap(F,M,T,p):
    V0=M*np.sqrt(1.4*287.05*T); Tt2=T*(1+.2*M*M); dt=p*(1+.2*M*M)**3.5/101325; th=Tt2/288.15; s=np.sqrt(th); N=np.linspace(17,108,92)[:,None]; W=515*(N/92)*dt/s; Fn=W*(np.sqrt(V0**2+2*1005*Tt2*.1335*(N/92)**2)-V0)
    nc=np.array([I(f,np.maximum.accumulate(Fn[:,i]),N[:,0]) for i,f in enumerate(F)]); n1=nc*s; n2=I(nc,[17,19,40,60,80,93,98,105],[67,68,86,97,107,112.4,114.6,117])*s; egt=I(nc,[17,19,35,50,70,80,93,98,105],[790,793,790,830,950,1030,1134,1169,1215])*th**.8-273.15
    ff=np.maximum(9.48e-6*(1+M)*np.sqrt(T/288.15)*np.maximum(F,0)*3600,215+95*p/101325); return dict(epr=None,n1=n1,n2=n2,n3=None,egt=egt,ff=ff)
if __name__=='__main__':
    T,p=atm(37000); M=np.full(3,.80); m=np.array([120e3,130e3,140e3]); D_,cl=drag('A330',m,M,p); r=trent(D_/2,M,np.full(3,T),np.full(3,p)); print('A330 FL370 M.80 120/130/140t  L/D',np.round(m*G0/D_,1),'N1',np.round(r['n1'],1),'(78.5 79.2 80.0) EPR',np.round(r['epr'],3),'EGT',np.round(r['egt']),'N3',np.round(r['n3'],1),'FF',np.round(r['ff']))
    T,p=atm(33000); m=np.array([145e3,155e3,165e3]); D_,cl=drag('A330',m,M,p); r=trent(D_/2,M,np.full(3,T),np.full(3,p)); print('A330 FL330 145/155/165t L/D',np.round(m*G0/D_,1),{k:np.round(v,2) for k,v in r.items()})
    T,p=atm(0); r=trent(np.array([0,8e3,316e3]),np.array([0,0,0.]),np.full(3,T),np.full(3,p)); print('Trent 慢车/起飞',{k:np.round(v,2) for k,v in r.items()})
    T,p=atm(35000); M=np.full(3,.78); m=np.array([72e3,78e3,86e3]); D_,cl=drag('A321N',m,M,p); r=leap(D_/2,M,np.full(3,T),np.full(3,p)); print('A321neo FL350 M.78 72/78/86t L/D',np.round(m*G0/D_,1),{k:(None if v is None else np.round(v,1)) for k,v in r.items()},'(85.8 103.7 724 1190)')
    T,p=atm(25000); r=leap(np.array([39.8e3]),np.array([.70]),np.array([T]),np.array([p])); print('爬升 FL250',{k:(None if v is None else np.round(v,1)) for k,v in r.items()},'(93.5 109.3 810 2100)')
    T,p=atm(0); r=leap(np.array([5e3,143e3]),np.array([0,0.]),np.full(2,T),np.full(2,p)); print('LEAP 慢车/起飞',{k:(None if v is None else np.round(v,1)) for k,v in r.items()})
