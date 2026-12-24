# Igreja de N. S. da Conceicao de Almofala, reproducao sintetica a partir de fotos. 1 unidade ~ 0,76 m; fachada em y=0, eixo em x=0
import re,sys,numpy as np,cv2
src=open('church.py').read();exec(src[:src.index('CAL=np.array')]);tail=src
CAL=np.array([240,239,235.]);PED=np.array([158,138,108.]);VD=np.array([40,72,62.]);DK=np.array([30,38,36.]);res=.0125;DEN=float(sys.argv[1]) if len(sys.argv)>1 else 1.
def arch(x,z,cx,z0,w,h):
    r=w/2;zc=z0+h-r;return (abs(x-cx)<r)&(z>=z0)&((z<zc)|((x-cx)**2+(z-zc)**2<r*r))
class Rel:   # relevo desenhado como imagem: profundidade, mascara e cor; vira pontos com normal calculada
    def __init__(s,u0,u1,z0,z1):
        s.u0,s.z0=u0,z0;s.W,s.H=int((u1-u0)/res),int((z1-z0)/res);s.d=np.zeros((s.H,s.W),np.float32);s.m=np.ones((s.H,s.W),bool);s.c=np.empty((s.H,s.W,3),np.float32);s.c[:]=CAL
        s.Z,s.U=np.mgrid[0:s.H,0:s.W].astype(np.float32)*res;s.Z+=z0;s.U+=u0
    def pol(s,pts):
        m=np.zeros((s.H,s.W),np.uint8);cv2.fillPoly(m,[np.round((np.array(pts,float)-(s.u0,s.z0))/res).astype(np.int32)],1);return m>0
    def st(s,m,d,c=None,add=False):
        s.d[m]=s.d[m]+d if add else d
        if c is not None:s.c[m]=c
    def rect(s,a,b,z0,z1,d,c=None):s.st((s.U>a)&(s.U<b)&(s.Z>z0)&(s.Z<z1),d,c)
    def vol(s,x,z,r,h=.12,sg=1):   # voluta em espiral
        dx,dz=(s.U-x)*sg,s.Z-z;q=np.hypot(dx,dz);k=q<r;a=np.arctan2(dz,dx);f=(q/r*2.2-a/(2*np.pi))%1;s.d[k]=np.maximum(s.d[k],h*(.45+.55*np.clip(np.minimum(f,1-f)*5,0,1))[k])
    def emit(s,o,ux,n,den,cls=1,y0=0.):
        o,ux,n=(np.array(v,float) for v in(o,ux,n));d=cv2.GaussianBlur(s.d,(0,0),1.3);gz,gu=np.gradient(d,res);ao=np.clip(1-.55*np.clip(cv2.GaussianBlur(d,(0,0),14)-d,0,.6),.5,1);lo=cv2.erode(d,np.ones((3,3)))
        N=int(s.m.mean()*s.W*s.H*res*res*den*DEN);j=rng.integers(0,s.W*s.H,int(N/max(s.m.mean(),1e-3)));j=j[s.m.ravel()[j]];st=np.hypot(gz,gu).ravel();ex=np.where((st>1.)&s.m.ravel())[0]
        if len(ex):j=np.r_[j,rng.choice(ex,int(len(ex)*res*res*den*DEN*2.2))]
        t=rng.random(len(j));dd=np.where(st[j]>1.,lo.ravel()[j]*(1-t)+d.ravel()[j]*t,d.ravel()[j]);u,z=s.U.ravel()[j]+rng.random(len(j))*res,s.Z.ravel()[j]+rng.random(len(j))*res
        p=o+u[:,None]*ux+dd[:,None]*n;p[:,2]+=z;nn=n-gu.ravel()[j][:,None]*ux-gz.ravel()[j][:,None]*np.array([0,0,1.]);nn/=np.linalg.norm(nn,axis=1)[:,None]
        c=s.c.reshape(-1,3)[j]*ao.ravel()[j][:,None]*(1-.10*vnoise(u+40,z*.5+9,.8,5)*vnoise(u+9,z+3,2.,6)-.10*np.clip((.9-z)/.9,0,1)*vnoise(u+9,z+1,.5,8))[:,None];add(p,c,cls,nn,noise=.003,amb=.60)
def bx(x0,x1,y0,y1,z0,z1,c=CAL,k=1,d=5200):
    d*=DEN;box(x0,x1,y0,y1,z0,z1,d,c,k,amb=.60);quad((x0,y0,z0),(x1-x0,0,0),(0,y1-y0,0),d,np.array(c)*.8,k,(0,0,-1),amb=.60)
def mold(x0,x1,y0,y1,L,**k):
    for z0,z1,o in L:bx(x0-o,x1+o,y0-o,y1+o,z0,z1,**k)
def loft(cx,cy,prof,n=8,den=9500,c=CAL,hole=None,rot=None,kl=1):   # solido de n faces: perfil (z, apotema)
    pr=np.array(prof,float);hp=np.pi/n;rot=0. if rot is None else rot;S_=np.hypot(*np.diff(pr,axis=0).T);A=S_*(pr[1:,1]+pr[:-1,1])*n*np.tan(hp);m=int(A.sum()*den*DEN)+50;i=rng.choice(len(A),m,p=A/A.sum());t=rng.random(m)
    a=pr[i,1]*(1-t)+pr[i+1,1]*t;z=pr[i,0]*(1-t)+pr[i+1,0]*t;f=rng.integers(0,n,m);u=(rng.random(m)*2-1)*a*np.tan(hp);th=f*2*np.pi/n+rot;dz,da=pr[i+1,0]-pr[i,0],pr[i+1,1]-pr[i,1];l=np.hypot(dz,da)+1e-9;sh=np.ones(m)
    if hole is not None:keep,off,sh=hole(f,u,z);a=a+off
    nr=dz/l;nz=-da/l;ct,sn=np.cos(th),np.sin(th);p=np.c_[cx+a*ct-u*sn,cy+a*sn+u*ct,z];nn=np.c_[nr*ct,nr*sn,nz];cc=np.tile(np.array(c,float),(m,1))*sh[:,None]
    if hole is not None:p,nn,cc=p[keep],nn[keep],cc[keep]
    add(p,cc,kl,nn,noise=.003,amb=.60)
def reveal(o,ux,n,cx,z0,w,h,dep,c,d=6000):   # ombreiras e fundo
    o,ux,n=(np.array(v,float) for v in(o,ux,n));r=w/2;zc=h-r;Ls=2*zc+np.pi*r;m=int(Ls*dep*d*DEN);t=rng.random(m)*Ls;q=rng.random(m)*dep;x=np.where(t<zc,cx-r,np.where(t>Ls-zc,cx+r,cx-r*np.cos((t-zc)/r)));z=z0+np.where(t<zc,t,np.where(t>Ls-zc,Ls-t,zc+r*np.sin(np.clip((t-zc)/r,0,np.pi))))
    p=o+x[:,None]*ux-q[:,None]*n;p[:,2]+=z;add(p,np.array(c)*(1-.35*q/dep)[:,None],1,np.sign(cx-x)[:,None]*ux,amb=.7)
def madeira(R,m,cx,w,z0,dp=-.38):
    s=np.abs(((R.U-cx)/w*4)%1-.5)<.44;R.d[m]=dp+.03*s[m];R.c[m]=VD*np.where(s[m],1.,.55)[:,None]
def aba(R,cx,z0,w,h,fr=.22):   # vao de verga curva com moldura caiada
    k=(R.U-cx)/(w/2);top=z0+h-.20*np.abs(k)**2-.07*(np.abs(k)>.68);kk=(R.U-cx)/(w/2+fr);t2=z0+h+fr+.16*np.clip(1-kk**2,0,1)
    R.st((np.abs(kk)<1)&(R.Z>z0-(fr if z0>.2 else 0))&(R.Z<t2),.07,None);m=(np.abs(k)<1)&(R.Z>z0)&(R.Z<top);R.d[m]=-.42;madeira(R,m,cx,w,z0,-.42)
# ---------------------------------------------------------------- fachada
H1=[(3.80,7.0),(3.82,8.25),(3.66,8.55),(3.35,8.68),(3.10,8.62),(2.96,8.75),(3.00,9.05),(2.92,9.38),(2.66,9.60),(2.38,9.62),(2.20,9.55),(2.08,9.70),(2.12,10.05),(2.02,10.35),(1.78,10.52),(1.55,10.50),(1.42,10.62),(1.44,10.95),(1.32,11.22),(1.08,11.36),(.86,11.32),(.74,11.45),(.80,11.68),(.76,11.98),(.60,12.10),(.40,12.08),(.36,12.42),(.46,12.55),(.46,12.85)]
R=Rel(-9.45,9.45,0,13)
g=R.pol([(x,z) for x,z in H1]+[(-x,z) for x,z in H1[::-1]]+[(-3.8,0),(3.8,0)])
def lado(sg):
    t=np.linspace(0,1,24);cv=[(7.95+.75*u,6.3-1.15*np.sin(u*np.pi/2)**1.3-.16*np.sin(u*2*np.pi)) for u in t];return R.pol([(sg*x,z) for x,z in [(3.7,0),(3.7,7.2),(4.82,7.2),(4.9,6.9),(5.2,6.45),(7.95,6.45)]+cv+[(8.7,5.0),(9.45,5.0),(9.45,0)]])
R.m=g|lado(1)|lado(-1);U,Z=R.U,R.Z;au=np.abs(U)
R.st((au>3.78)&(au<4.80)&(Z<6.7),.14);R.st((au>8.45)&(Z<4.6),.14);R.st((au>4.9)&(au<8.35)&(Z>6.05)&(Z<6.45),.16)
for a_,b_ in((3.70,4.88),(8.37,9.45)):
    R.st((au>a_)&(au<b_)&(Z<1.9),.20)
    for z0,z1,d in((1.9,2.08,.30),(2.08,2.32,.24),(2.32,2.45,.30)):R.st((au>a_-.04)&(au<b_)&(Z>z0)&(Z<z1),d)
R.st(Z<.22,.22)
for x,z,r in((3.52,8.33,.26),(2.70,9.30,.26),(1.84,10.22,.24),(1.14,11.06,.22),(.60,11.86,.18)):
    for sg in(-1,1):R.vol(sg*x,z,r,.13,sg)
for sg in(-1,1):
    R.vol(sg*5.06,6.55,.22,.14,-sg);R.vol(sg*5.1,5.9,.20,.12,sg);R.vol(sg*8.35,5.55,.26,.14,sg);aba(R,sg*6.75,0,1.45,3.25)
# portada, janelas do coro, oculo, nicho
R.rect(-1.33,1.33,0,5.06,.16,PED);m=(au<1.05)&(Z<4.72);R.d[m]=-.42;madeira(R,m,0,2.1,0,-.42);R.rect(-1.05,1.05,3.55,3.68,-.33,VD*1.2)
for sg in(-1,1):
    R.rect(sg*2.95-.82,sg*2.95+.82,4.18,6.98,.12,PED);m=(np.abs(U-sg*2.95)<.52)&(Z>4.5)&(Z<6.72);madeira(R,m,sg*2.95,1.04,4.5)
orn=(np.abs(Z-(5.75+.95*np.clip(1-au/1.35,0,1)**1.5+.10*np.abs(np.sin(au*7))))<.085)&(au<1.35);R.st(orn,.09)
q=np.hypot(U,Z-7.5);a_=np.arctan2(Z-7.5,U);R.st(q<.72,.04);k=q<.56*(1+.06*np.cos(4*a_));R.d[k]=-.55;R.c[k]=DK
k=arch(U,Z,0,9.62,1.05,1.62);R.st(k,.07);k=arch(U,Z,0,9.72,.78,1.42);R.d[k]=-.32
R.st((au<.62-.5*np.clip((9.62-Z)/.55,0,1))&(Z>9.07)&(Z<9.62),.18)
R.emit((0,0,0),(1,0,0),(0,-1,0),9500)
bx(-1.78,1.78,-.46,-.1,5.10,5.24,PED*.62);bx(-1.62,1.62,-.36,-.1,5.02,5.10,PED*.7)
reveal((0,.32,0),(1,0,0),(0,-1,0),0,9.72,.5,1.0,.0001,CAL)
loft(0,.12,[(9.72,.17),(9.95,.13),(10.35,.17),(10.55,.10),(10.62,.12),(10.78,.02)],10,9000)   # imagem no nicho
# espessura das empenas (rolos das volutas)
def espessura(pts,y1,c=CAL):
    pts=np.array(pts,float);sg=np.diff(pts,axis=0);l=np.hypot(*sg.T)
    m=int(l.sum()*y1*6000*DEN);i=rng.choice(len(l),m,p=l/l.sum());t=rng.random(m);p=pts[i]+sg[i]*t[:,None];n=np.c_[sg[i,1],0*t,-sg[i,0]]/l[i][:,None];add(np.c_[p[:,0],rng.random(m)*y1,p[:,1]],np.tile(c,(m,1)),1,n,noise=.003,amb=.6)
def dens(P_):
    P_=np.array(P_,float);o=[P_[0]]
    for a,b in zip(P_[:-1],P_[1:]):o+=[a+(b-a)*t for t in np.linspace(0,1,4)[1:]]
    return np.array(o)
espessura(dens(H1),1.0);e=dens(H1);e[:,0]*=-1;espessura(e[::-1],1.0)
xx,zz=uv(-3.8,3.8,6.5,12.85,4500*DEN);k=R.m[np.clip((zz/res).astype(int),0,R.H-1),np.clip(((xx+9.45)/res).astype(int),0,R.W-1)];add(np.c_[xx[k],np.full(k.sum(),1.),zz[k]],CAL*.93,1,(0,1,0),amb=.6)
bx(-.05,.05,.45,.55,12.85,13.65,(215,215,212),d=20000);bx(-.24,.24,.45,.55,13.28,13.38,(215,215,212),d=20000)
for sg in(-1,1):   # cimalhas das pilastras e pinaculos
    mold(sg*4.29-.51,sg*4.29+.51,-.14,.9,[(6.45,6.62,.06),(6.62,6.95,.02),(6.95,7.10,.14),(7.10,7.27,.24)]);mold(sg*4.29-.36,sg*4.29+.36,.0,.72,[(7.27,7.55,.02)])
    loft(sg*4.29,.36,[(7.55,.36),(7.7,.34),(8.35,.19),(8.42,.27),(8.55,.27),(8.62,.2),(8.8,.23),(9.02,.02)],4,7000)
    mold(sg*8.95-.42,sg*8.95+.42,-.14,.85,[(4.55,4.68,.05),(4.68,4.9,.02),(4.9,5.02,.12),(5.02,5.14,.2)]);loft(sg*8.95,.3,[(5.14,.34),(5.32,.34),(5.55,.18),(5.95,.17),(6.0,.27),(6.12,.27),(6.2,.16),(6.42,.02)],4,7000)
t=np.linspace(0,1,24)
espessura([(8.7,5.14)]+[(7.95+.75*u,6.3-1.15*np.sin(u*np.pi/2)**1.3-.16*np.sin(u*2*np.pi)) for u in t[::-1]],1.0)
for sg in(1,):
    xx,yy=uv(4.8,8.0,0,1.9,5000*DEN);add(np.c_[xx,yy,0*xx+6.45],CAL,1,(0,0,1),amb=.6);quad((3.8,1.0,5),(4.4,0,0),(0,0,1.45),4000*DEN,CAL*.93,1,(0,1,0),amb=.6)
# ---------------------------------------------------------------- sineira cega (direita)
Q=Rel(5.46,8.06,6.45,10.1);cx=6.76;hu=np.abs(Q.U-cx);top=np.where(hu<1.3,8.88+1.05*np.clip(1-hu/1.12,0,1)**.8+.09*np.abs(np.sin(hu*8.5)),0);Q.m=Q.Z<top
Q.st((hu>.62)&(Q.Z<8.6),.10);Q.rect(5.4,8.1,8.5,8.88,.18);Q.rect(5.4,8.1,6.45,6.85,.14);Q.rect(5.4,8.1,7.0-.05,7.05,.16);k=arch(Q.U,Q.Z,cx,6.9,1.1,2.0);Q.st(k,.16);k=arch(Q.U,Q.Z,cx,6.95,.86,1.8);Q.d[k]=-.3
for x,z,r in((.95,9.05,.2),(.55,9.42,.17)):
    for sg in(-1,1):Q.vol(cx+sg*x,z,r,.2,sg)
Q.emit((0,0,0),(1,0,0),(0,-1,0),9000)
hh=np.linspace(-1.29,1.29,60);espessura([(cx+h,8.88+1.05*max(1-abs(h)/1.12,0)**.8+.09*abs(np.sin(abs(h)*8.5))) for h in hh[::-1]],1.7)
for x,nx in((5.46,-1),(8.06,1)):quad((x,0,6.45),(0,1.7,0),(0,0,2.45),5200*DEN,CAL,1,(nx,0,0),amb=.6)
mold(5.46,8.06,0,1.7,[(8.5,8.62,.05),(8.62,8.74,.10),(8.74,8.88,.17)]);mold(5.46,8.06,0,1.7,[(6.45,6.6,.08)])
xx,zz=uv(5.46,8.06,6.45,9.95,4500*DEN);h=abs(xx-cx);k=zz<8.88+1.05*np.clip(1-h/1.12,0,1)**.8;add(np.c_[xx[k],np.full(k.sum(),1.7),zz[k]],CAL*.93,1,(0,1,0),amb=.6)
# ---------------------------------------------------------------- torre (esquerda)
TX,TY,hw=-6.86,2.52,2.27
def face(o,ux,n,z0,op=True):
    T=Rel(-hw,hw,z0,10.2);au=np.abs(T.U);T.st(au>1.62,.13);T.rect(-1.72,1.72,6.2,6.42,.10)
    if op:
        T.st((au<1.18)&(au>.5)&(T.Z>6.42)&(T.Z<6.75),.22);T.st((au<1.10)&(au>.56)&(T.Z>=6.75)&(T.Z<8.25),.15);T.st((au<1.18)&(au>.5)&(T.Z>=8.2)&(T.Z<8.45),.24);k=arch(T.U,T.Z,0,6.42,1.42,2.92)&(T.Z>8.4);T.st(k,.18)
        k=(T.Z<9.1+1.05*np.clip(1-au/1.2,0,1)**1.1+.12*np.abs(np.sin(au*6)))&(T.Z>8.45)&(au<1.2);T.st(k&~arch(T.U,T.Z,0,6.42,1.42,2.92),.08)
        for x,z,r in((1.0,8.85,.22),(.62,9.4,.22),(.22,9.85,.17)):
            for sg in(-1,1):T.vol(sg*x,z,r,.17,sg)
        T.m&=~arch(T.U,T.Z,0,6.42,.96,2.55)
    T.emit(o,ux,n,8200)
    if op:reveal(o,ux,n,0,6.42,.96,2.55,.75,CAL*.95)
y0t,y1t=TY-hw,TY+hw;face((TX,y0t,0),(1,0,0),(0,-1,0),4.9);face((TX-hw,TY,0),(0,-1,0),(-1,0,0),4.2);face((TX+hw,TY,0),(0,1,0),(1,0,0),6.2);face((TX,y1t,0),(-1,0,0),(0,1,0),5.2);quad((-9.4,0,4.98),(4.9,0,0),(0,y1t+.1,0),2500*DEN,CAL,1,(0,0,1),amb=.6);quad((-8.2,0,6.43),(3.6,0,0),(0,y0t+.05,0),4000*DEN,CAL,1,(0,0,1),amb=.6)
quad((TX-hw,y0t,6.42),(2*hw,0,0),(0,2*hw,0),2500*DEN,PED*.8,1,(0,0,1))
for ax in((TX-hw-.1,TX-hw+.6,y0t-.13,y0t+.5),(TX+hw-.6,TX+hw+.1,y0t-.13,y0t+.5),(TX-hw-.1,TX-hw+.6,y1t-.5,y1t+.13),(TX+hw-.6,TX+hw+.1,y1t-.5,y1t+.13)):mold(*ax,[(10.12,10.3,.06),(10.3,10.5,.02),(10.5,10.62,.12),(10.62,10.76,.2)])
mold(TX-hw,TX+hw,y0t,y1t,[(10.2,10.76,.02),(10.76,10.98,.06),(10.98,11.12,.16),(11.12,11.26,.24),(11.26,11.42,.34),(11.42,11.57,.44)])
for x in(TX-hw-.13,TX+hw):   # quinas
    for y in(y0t-.13,y1t):bx(x,x+.13,y,y+.13,4.95,10.15,d=16000)
# sino
loft(TX,1.2,[(7.0,.36),(7.08,.34),(7.4,.24),(7.8,.2),(7.95,.05)],16,9000,c=(92,88,66),kl=3);bx(TX-.5,TX+.5,1.14,1.26,8.0,8.1,(96,74,52),3)
# tambor octogonal, lanterna, cupula e coruchéu
loft(TX,TY,[(11.57,1.74),(12.95,1.74),(12.95,1.81),(13.08,1.83),(13.08,1.93),(13.22,1.99),(13.26,1.80),(13.62,1.72)],8)
def furo(f,u,z):
    c=f%2==0;e=np.hypot(u/.44,(z-15.12)/.66);ho=c&(e<1);off=np.where(c&(e<1.42)&(e>=1),.07,0.)+np.where((~c)&(np.abs(u)<.42)&(z>14.6)&(z<15.7),.05*np.abs(np.sin(u*9))+.04*np.abs(np.sin(z*8)),0);return ~ho,off,np.where(c&(e>=1)&(e<1.1),.72,1.)
loft(TX,TY,[(13.62,1.70),(13.8,1.52),(14.05,1.34),(14.4,1.22),(15.0,1.2),(15.95,1.22),(16.05,1.3),(16.2,1.36),(16.3,1.44)],8,hole=furo)
loft(TX,TY,[(14.2,.72),(16.0,.72)],8,c=CAL*.35,den=3000)
for f in range(4):   # sobrancelhas curvas sobre os oculos e volutas na base
    th=f*np.pi/2;ct,sn=np.cos(th),np.sin(th);m=int(26000*DEN);a=rng.random(m)*np.pi;w=rng.random(m);rr_=.60+.12*rng.random(m);u=rr_*np.cos(a);z=15.62+.55*rr_/.7*np.sin(a);r0=1.22+.24*w;add(np.c_[TX+r0*ct-u*sn,TY+r0*sn+u*ct,z],np.tile(CAL,(m,1)),1,np.c_[.5*ct-np.cos(a)*sn,.5*sn+np.cos(a)*ct,np.sin(a)],amb=.6)
    for d in(-1,1):
        th2=th+np.pi/4;loft(TX+1.72*np.cos(th2)-d*.35*np.sin(th2),TY+1.72*np.sin(th2)+d*.35*np.cos(th2),[(13.6,.12),(13.7,.14),(13.8,.12),(13.86,.04)],8,9000)
loft(TX,TY,[(16.3,1.3),(16.32,1.24),(16.95,1.24),(16.97,1.12),(17.3,1.06),(17.42,1.18),(17.55,1.32),(17.72,1.35),(17.80,1.24),(17.95,.98),(18.2,.66),(18.55,.46),(18.95,.38),(19.05,.44),(19.2,.46),(19.28,.34),(19.9,.25),(20.02,.19),(20.2,.17),(20.24,.22),(20.34,.22),(20.4,.15),(21.0,.012)],8)
for sx in(-1,1):
    for sy in(-1,1):
        x,y=TX+sx*1.80,TY+sy*1.80;loft(x,y,[(11.57,.30),(13.1,.30),(13.12,.22),(14.1,.18)],4,8000);loft(x,y,[(14.1,.18),(14.35,.22),(14.7,.33),(14.95,.35),(15.12,.27),(15.24,.14),(15.5,.12),(15.54,.18),(15.64,.18),(15.68,.12),(16.2,.012)],8,9000)
# ---------------------------------------------------------------- corpo: naves laterais, nave, capela-mor e sacristia
L,M=17.8,30.4
def parede(o,ux,n,w,z1,wins,den=6200):
    T=Rel(0,w,0,z1);T.st(T.Z<.22,.1)
    for y0 in wins:aba(T,y0,1.75,1.32,2.25,.26)
    T.emit(o,ux,n,den)
parede((9.3,0.9,0),(0,1,0),(1,0,0),L-.9,5.05,[3.9,9.1,13.4]);parede((9.2,L,0),(0,1,0),(1,0,0),M-L,4.75,[3.4]);parede((-9.3,L,0),(0,-1,0),(-1,0,0),L-2*hw,5.05,[2.4,5.9,10.4]);parede((-4.6,M,0),(0,-1,0),(-1,0,0),M-L,6.4,[6.2])
quad((-9.4,0,0),(0,2*hw,0),(0,0,4.4),6000*DEN,CAL,1,(-1,0,0),amb=.6);mold(-9.4,-8.55,2*hw-.7,2*hw+.1,[(0,1.9,.06),(1.9,2.4,.14),(4.9,5.1,.16)])
bx(-9.4,-8.6,0,.8,0,4.6);bx(8.6,9.4,0,.8,0,4.6)
def empena(y,ny,pts,c=CAL):
    P_=np.array(pts,float);xs,zs=uv(P_[:,0].min(),P_[:,0].max(),0,P_[:,1].max(),4200*DEN);k=(zs<np.interp(xs,P_[:,0],P_[:,1]))&~(arch(xs,zs,0,0,4.1,6.3)&(ny>0)&(y<L+1));add(np.c_[xs[k],np.full(k.sum(),y),zs[k]],c*(1-.10*vnoise(xs[k]+30,zs[k],1.1,7))[:,None],1,(0,ny,0),amb=.6)
EN=[(-9.7,5.35),(-4.7,7.15),(-4.7,7.75),(0,10.15),(4.7,7.75),(4.7,7.15),(9.7,5.35)];EC=[(-4.9,6.7),(0,8.95),(4.7,6.75),(4.71,6.2),(9.5,4.95)]
empena(L+.35,1,EN);empena(M,1,EC,CAL*.97)
def fita(pts,y0,y1,c):
    pts=np.array(pts,float)
    for a,b in zip(pts[:-1],pts[1:]):
        l=np.hypot(*(b-a));n=np.array([-(b-a)[1],0,(b-a)[0]])/l;quad((a[0],y0,a[1]),(b[0]-a[0],0,b[1]-a[1]),(0,y1-y0,0),5000*DEN,c,1,n if n[2]>0 else -n,amb=.6)
fita(EN,L-.05,L+.35,CAL*.96);fita(EC,M-.4,M,CAL*.86)
r2=np.random.default_rng(3);TC=r2.random((400,90));TD=r2.random((400,90))
def telha(xe,ze,xr,zr,y0,y1,d=7500):   # capa e canal, cor por telha e manchas escuras
    l=np.hypot(xr-xe,zr-ze);m=int(l*(y1-y0)*1.25*d*DEN);t=rng.random(m)*l;y=y0+(y1-y0)*rng.random(m);pt=.36;row=.62;i=(y/pt).astype(int);j=(t/row).astype(int);f=(y/pt)%1-.5;h=.085*np.cos(f*2*np.pi)+.035*(1-(t/row)%1);ex=np.array([(xr-xe)/l,0,(zr-ze)/l]);up=np.array([-ex[2],0,ex[0]]);up*=np.sign(up[2])
    dy=.085*2*np.pi/pt*np.sin(f*2*np.pi);n=up+dy[:,None]*np.array([0,1,0]);n/=np.linalg.norm(n,axis=1)[:,None];tc,td=TC[i%400,j%90],TD[i%400,j%90];mm=vnoise(y*3+20,t*2.2+20,.5,77)*(td>.62)+.25*vnoise(y+20,t+20,1.6,78);c=np.array([206,118,78.])*(.84+.30*tc)[:,None]*np.array([1,1,1.]);c=c*(1-.70*np.clip(mm*1.9-.75,0,1))[:,None]*np.clip(.62+.38*(h+.09)/.17,.5,1)[:,None]*np.where((t/row)%1<.07,.72,1)[:,None]
    p=np.c_[xe+ex[0]*t,y,ze+ex[2]*t]+h[:,None]*up;add(p,c,4,n,noise=.004,amb=.62)
telha(9.75,4.95,4.65,6.85,.95,L);telha(-9.75,4.95,-4.65,6.85,2*hw+.05,L);telha(5.0,7.25,0,9.7,.95,L);telha(-5.0,7.25,0,9.7,2*hw+.05,L);telha(-4.55,7.25+.22,0,9.7,.95,2*hw+.05)
telha(9.6,4.6,4.65,6.0,L+.35,M-.4);telha(4.95,6.45,0,8.6,L+.35,M-.4);telha(-5.05,6.3,0,8.6,L+.35,M-.4)
for x,z0,z1,y0,y1 in((4.65,6.8,7.3,.95,L),(-4.65,6.8,7.3,2*hw,L),(4.65,5.95,6.5,L+.35,M)):quad((x,y0,z0),(0,y1-y0,0),(0,0,z1-z0),5000*DEN,CAL*.82,1,(np.sign(x),0,0),amb=.6)
for y0,y1,z in((.9,L,9.78),(L+.35,M,8.68)):
    m=int((y1-y0)*7000*DEN);a=rng.random(m)*np.pi;y=y0+(y1-y0)*rng.random(m);add(np.c_[.17*np.cos(a),y,z+.14*np.sin(a)-.06],np.array([200,112,74.])*(.8+.3*TC[(y/.62).astype(int)%400,3])[:,None],4,np.c_[np.cos(a),0*a,np.sin(a)])
for x,z,y0,y1 in((9.42,4.83,.95,L),(-9.42,4.83,2*hw,L),(9.3,4.5,L,M),(4.78,7.12,.95,L),(-4.78,7.12,2*hw,L),(-4.75,6.2,L,M)):   # beira-seveira
    m=int((y1-y0)*3800*DEN);y=y0+(y1-y0)*rng.random(m);q=rng.random(m);add(np.c_[x+np.sign(x)*.18*q,y,z+.05*np.cos(y/.36*2*np.pi)+.10*q],CAL*.86,1,(np.sign(x)*.7,0,-.7),amb=.6)
# piso da nave (aparece no corte)
quad((-9,.6,.03),(18,0,0),(0,L-.9,0),1500*DEN,(170,120,92),0,(0,0,1),amb=.9);quad((-4.4,L-.3,.03),(13.3,0,0),(0,M-L,0),1500*DEN,(170,120,92),0,(0,0,1),amb=.9)
# ---------------------------------------------------------------- interior (fotos 360 do levantamento e do altar)
WD=np.array([96,70,48.]);EB=np.array([52,38,30.]);NX=4.05
def viga(a,b,w,h,c=WD,d=5200):   # peca de madeira entre dois pontos
    a,b=np.array(a,float),np.array(b,float);l=np.linalg.norm(b-a);t=(b-a)/l;q=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0));q/=np.linalg.norm(q);u=np.cross(q,t)
    for n1,w1,n2,w2 in((q,w,u,h),(-q,w,u,h),(u,h,q,w),(-u,h,q,w)):quad(a+n1*w1/2-n2*w2/2,b-a,n2*w2,d*DEN,c,3,n1,amb=.82)
def telhavao(xe,ze,xr,zr,y0,y1):   # face de baixo do telhado: caibros, ripas e telha aparente
    n=np.array([zr-ze,0,xe-xr])*np.sign(xe-xr);n/=np.linalg.norm(n);n=-np.abs(n[2])*np.array([0,0,1.])+np.array([n[0],0,0])*0
    m=int(np.hypot(xr-xe,zr-ze)*(y1-y0)*4600*DEN);t,y=rng.random(m),y0+(y1-y0)*rng.random(m);l=np.hypot(xr-xe,zr-ze);cb=np.abs((y/.72)%1-.5)>.40;rp=np.abs((t*l/.42)%1-.5)>.34
    c=np.where((cb|rp)[:,None],WD*1.05,np.array([172,98,62.])*(.62+.5*rng.random(m))[:,None]);add(np.c_[xe+(xr-xe)*t,y,ze+(zr-ze)*t-.17-.10*cb-.05*rp],c,4,(0,0,-1),amb=.80)
telhavao(NX,7.62,0,9.7,1,L-.3);telhavao(-NX,7.62,0,9.7,1,L-.3);telhavao(9.2,5.15,4.75,6.8,1,L-.1);telhavao(-9.2,5.15,-4.75,6.8,2*hw+.4,L-.1);telhavao(9.1,4.75,4.75,5.95,L+.3,M-.5)
for y in(4.7,8.0,11.3,14.6):   # tesouras de linha alta
    viga((-NX,y,7.35),(NX,y,7.35),.24,.30);viga((-NX,y,7.4),(0,y,9.35),.20,.22);viga((NX,y,7.4),(0,y,9.35),.20,.22);viga((-1.9,y,8.45),(1.9,y,8.45),.16,.18)
for sg in(-1,1):   # paredes da nave, com uma passagem para cada corredor
    T=Rel(1.,L-.3,0,7.6);T.st(T.Z<.25,.05,np.array([150,96,70.]));k=(np.abs(T.U-9.2)<.75)&(T.Z<3.1);T.m&=~k;T.st((np.abs(T.U-9.2)<.92)&(T.Z<3.28)&~k,.04,PED*1.05);T.emit((sg*NX,0,0),(0,1,0),(-sg,0,0),5200)
    for y,n in((8.45,1),(9.95,-1)):quad((sg*NX,y,0),(sg*.65,0,0),(0,0,3.1),5200*DEN,PED*1.05,1,(0,n,0),amb=.8)
    quad((sg*NX,8.45,3.1),(sg*.65,0,0),(0,1.5,0),5200*DEN,PED,1,(0,0,-1),amb=.8)
    xx,zz=uv(1.,L-.1,0,6.9,2600*DEN);k=~((np.abs(xx-9.2)<.75)&(zz<3.1));add(np.c_[np.full(k.sum(),sg*4.7),xx[k],zz[k]],CAL*.95,1,(sg,0,0),amb=.8)
W_=Rel(-NX,NX,0,9.6);W_.m=W_.Z<7.55+2.0*(1-np.abs(W_.U)/NX);au=np.abs(W_.U)   # verso da fachada
for k in((au<1.2)&(W_.Z<4.9),(np.abs(au-2.95)<.62)&(W_.Z>4.4)&(W_.Z<6.8),np.hypot(W_.U,W_.Z-7.5)<.6):W_.st(k,-.35,VD)
W_.emit((0,1.02,0),(1,0,0),(0,1,0),4200)
quad((-NX,1.,4.16),(2*NX,0,0),(0,3.3,0),5200*DEN,WD,3,(0,0,1),amb=.85);quad((-NX,1.,4.0),(2*NX,0,0),(0,3.3,0),5200*DEN,WD*.8,3,(0,0,-1),amb=.85);viga((-NX,4.3,4.05),(NX,4.3,4.05),.2,.34,EB);viga((-NX,4.3,5.3),(NX,4.3,5.3),.16,.12,EB,8000)
for x in np.arange(-NX+.12,NX,.27):loft(x,4.3,[(4.2,.07),(4.45,.05),(4.75,.085),(5.0,.05),(5.25,.06)],6,9000,c=EB,kl=3)
# arco-cruzeiro em pedra, com nichos laterais
A_=Rel(-NX,NX,0,9.7);A_.m=A_.Z<7.6+2.05*(1-np.abs(A_.U)/NX);au=np.abs(A_.U);AW,AH=4.1,6.3;ab=arch(A_.U,A_.Z,0,0,AW,AH);an=arch(A_.U,A_.Z,0,0,AW+.95,AH+.475)&~ab
A_.st(an,.14,PED*1.12);A_.st((au>AW/2-.05)&(au<AW/2+.72)&(A_.Z>3.92)&(A_.Z<4.25),.30,PED*1.12);jt=an&(A_.Z>4.25)&(np.abs((np.arctan2(A_.Z-4.25,A_.U)/(np.pi/7)+.5)%1-.5)<.018);A_.d[jt]=.08;A_.rect(-.24,.24,6.25,6.95,.24,PED*1.12)
for sg in(-1,1):
    k=arch(A_.U,A_.Z,sg*3.3,1.9,.85,1.9);A_.d[k]=-.4
    q=np.hypot(A_.U-sg*3.3,A_.Z-3.9);k=(q>.52)&(q<.86)&(A_.Z>3.95);A_.st(k,.09);k&=np.abs(np.sin(np.arctan2(A_.Z-3.9,A_.U-sg*3.3)*9))>.8;A_.d[k]=.16
    loft(sg*3.3,L-.12,[(1.92,.16),(2.6,.13),(2.95,.15),(3.05,.07),(3.2,.10),(3.34,.02)],10,8000,c=((66,104,140) if sg<0 else (96,70,62)),kl=3)
A_.m&=~ab;A_.emit((0,L-.35,0),(1,0,0),(0,-1,0),6800);reveal((0,L-.5,0),(1,0,0),(0,-1,0),0,0,AW,AH,.9,PED*1.08)
B_=Rel(-3.6,3.6,0,8.2);B_.m=(B_.Z<6.3+1.9*(1-np.abs(B_.U)/3.6))&~arch(B_.U,B_.Z,0,0,AW,AH);B_.emit((0,L+.4,0),(1,0,0),(0,1,0),3500)
# capela-mor: paredes, forro de madeira escura, degraus e altar com tres nichos
YB=M-1.2;CX=3.6
for sg in(-1,1):quad((sg*CX,L+.35,0),(0,YB-L-.35,0),(0,0,6.05),4600*DEN,CAL,1,(-sg,0,0),amb=.82)
def forro(x0,z0,x1,z1):
    m=int(np.hypot(x1-x0,z1-z0)*(YB-L-.35)*5200*DEN);t=rng.random(m);y=L+.35+(YB-L-.35)*rng.random(m);q=x0+(x1-x0)*t;add(np.c_[q,y,z0+(z1-z0)*t],np.where((np.abs((t*np.hypot(x1-x0,z1-z0)/.36)%1-.5)>.46)[:,None],EB*.6,EB*1.25),3,(0,0,-1),amb=.85)
forro(-CX,6.05,-1.35,7.75);forro(CX,6.05,1.35,7.75);forro(-1.35,7.75,1.35,7.75)
G_=Rel(-CX,CX,0,7.8);G_.m=G_.Z<np.interp(np.abs(G_.U),[0,1.35,CX],[7.75,7.75,6.05]);au=np.abs(G_.U)
for x,w_ in((1.22,.30),(2.75,.26)):G_.st((np.abs(au-x)<w_/2)&(G_.Z>1.75)&(G_.Z<5.0),.12);G_.st((np.abs(au-x)<w_/2+.16)&(G_.Z>4.9)&(G_.Z<5.15),.22)
k=arch(G_.U,G_.Z,0,2.6,2.55,3.75)&(G_.Z>5.0);G_.st(k,.14);k=arch(G_.U,G_.Z,0,2.6,2.0,3.35);G_.d[k]=-.55
for sg in(-1,1):
    k=arch(G_.U,G_.Z,sg*1.98,2.3,1.15,2.1);G_.st(k,.08);k=arch(G_.U,G_.Z,sg*1.98,2.3,.88,1.85);G_.d[k]=-.4
    q=np.hypot(G_.U-sg*1.98,G_.Z-5.1);k=(q>.42)&(q<.70)&(G_.Z>5.15);G_.st(k,.09);loft(sg*1.98,YB+.12,[(2.32,.18),(3.0,.14),(3.4,.17),(3.5,.07),(3.64,.10),(3.78,.02)],10,9000,c=((120,72,56) if sg>0 else (74,92,122)),kl=3)
for x,z in((-.28,6.55),(0,6.72),(.28,6.55)):G_.vol(x,z,.2,.12)
G_.emit((0,YB,0),(1,0,0),(0,-1,0),7600);loft(0,YB+.2,[(3.15,.30),(3.35,.34),(3.6,.2),(4.3,.24),(4.75,.2),(4.88,.09),(5.06,.13),(5.24,.03)],10,11000,c=(92,96,84),kl=3);bx(-.6,.6,YB+.0,YB+.5,2.62,3.15,CAL,1)
bx(-3.4,3.4,YB-.62,YB,.9,1.75,CAL,1);bx(-1.35,1.35,YB-2.0,YB-1.2,.9,1.72,(236,234,228),3);bx(-.3,.3,YB-.55,YB-.2,1.75,2.3,(214,170,78),3,9000)
for i in range(3):bx(-CX,CX,YB-3.4+.42*i,YB,.3*i,.3*(i+1),(166,152,132),1,4200)
# piso de tijoleira em diagonal e bancos
xx,yy=uv(-NX,NX,1.,L,5200*DEN);a_,b_=(xx+yy)*.7071/.40,(xx-yy)*.7071/.40;jo=(np.abs(a_%1-.5)>.46)|(np.abs(b_%1-.5)>.46);add(np.c_[xx,yy,0*xx+.05],np.array([176,106,78.])*(.80+.34*TC[a_.astype(int)%400,b_.astype(int)%90])[:,None]*np.where(jo,.72,1)[:,None],0,(0,0,1),amb=.9)
quad((-CX,L,.05),(2*CX,0,0),(0,YB-3.4-L,0),4200*DEN,(168,104,78),0,(0,0,1),amb=.9)
for sg in(-1,1):
    for y0 in np.arange(5.6,15.2,1.2):
        x0=sg*.95 if sg>0 else -3.55;bx(x0,x0+2.6,y0,y0+.42,.50,.57,WD*1.35,3);bx(x0,x0+2.6,y0+.40,y0+.47,.78,1.12,WD*1.35,3);bx(x0,x0+.09,y0,y0+.46,0,1.1,WD*1.2,3);bx(x0+2.51,x0+2.6,y0,y0+.46,0,1.1,WD*1.2,3)
NB=sum(map(len,P))
# ---------------------------------------------------------------- entorno
xx,yy=uv(-46,46,-46,62,1450*DEN);k=~((xx<9.3)&(xx>np.where(yy<L,-9.3,-4.6))&(yy>.6)&(yy<M));xx,yy=xx[k],yy[k];r=np.hypot(xx,yy-8);praca=(xx>-15)&(xx<21)&(yy>-24)&(yy<44);rua=(xx<=-17)&(xx>-27)
a,b=(xx+yy)*.7071/.42,(xx-yy)*.7071/.21;jo=(np.abs(a%1-.5)>.44)|(np.abs(b%1-.5)>.40);tn=.88+.2*TC[a.astype(int)%400,b.astype(int)%90]
c=np.where(rua[:,None],np.array([112,112,112.]),np.where(praca[:,None],np.array([196,190,176.])*tn[:,None]*np.where(jo,.84,1)[:,None],np.array([198,172,132.])*(.8+.3*vnoise(xx+60,yy+60,.8,33))[:,None]));c=c*(.88+.2*vnoise(xx+60,yy+60,2.3,32))[:,None];v=praca|rua;keep=rng.random(len(xx))<np.clip(1.6-r/46,.10,1)
fx=rua&(np.abs(xx+22)<.12);c=np.where(fx[:,None],np.array([222,186,96.]),c);add(np.c_[xx,yy,-.02+.05*(~v)*(vnoise(xx+60,yy+60,3,33)-.5)][keep],c[keep],0,(0,0,1),noise=.01)
for x0,x1,y0,y1 in((-15.2,-15,-24,44),(21,21.2,-24,44),(-15,21,-24.2,-24)):box(x0,x1,y0,y1,-.02,.22,2500*DEN,(236,235,230),0)
# cruzeiro: base piramidal caiada e cruz de madeira
loft(13.5,-16.5,[(0,1.75),(2.5,.62),(2.5,.02)],4,5000);bx(13.35,13.65,-16.62,-16.38,2.5,6.2,(104,72,54),3,9000);bx(12.45,14.55,-16.62,-16.38,4.75,5.08,(104,72,54),3,9000)
def coq(x,y,h,sd):   # coqueiro inclinado pelo vento
    q=np.random.default_rng(sd);m=int(15000*DEN)+2000;t=q.random(m);a=q.random(m)*2*np.pi;lx=q.uniform(-1.4,-.4);rr=.16+.10*(1-t)**5;bend=lambda u:np.c_[x+lx*u**2,y+.5*np.sin(u*1.4+sd)-.5*np.sin(sd),h*u];b=bend(t);add(b+np.c_[rr*np.cos(a),rr*np.sin(a),0*a],(134,122,104),2,np.c_[np.cos(a),np.sin(a),0*a]);top=bend(np.array([1.]))[0]
    for i in range(24):
        az=q.random()*2*np.pi;el=q.uniform(-.5,1.2);Lf=q.uniform(2.4,3.3);n=int(7000*DEN)+500;s=q.random(n)**.8;w=(np.round(q.uniform(-1,1,n)*1)).astype(float);w=np.where(w==0,q.choice([-1,1],n),w);k=np.round(s*34)/34;hz=np.array([np.cos(az),np.sin(az),0]);sd_=np.array([-np.sin(az),np.cos(az),0]);ce,se=np.cos(el),np.sin(el);c0=top+Lf*k[:,None]*(hz*ce+np.array([0,0,se]));c0[:,2]-=1.7*k**2;c0[:,0]-=.7*k**2;ln=.62*np.sin(np.pi*np.clip(k*.9+.08,0,1))**.7*q.random(n);p=c0+sd_*(w*ln*.85)[:,None]+hz*(ln*.4)[:,None];p[:,2]-=ln*.55
        add(p,np.array([88,118,58.])*q.uniform(.7,1.25),2,(0,0,1),noise=.012,amb=.75)
q=np.random.default_rng(12)
for i in range(26):coq(q.uniform(-45,-30),q.uniform(8,58),q.uniform(8,13.5),300+i)
for i in range(9):coq(q.uniform(24,44),q.uniform(46,60),q.uniform(9,13),400+i)
exec(tail[tail.index('def tree('):tail.index('for i,(x,y,h) in enumerate([(-15')])
for i,(x,y,h,r_) in enumerate([(18,30,4.6,2.0),(24,20,5.2,2.3),(-12,41,4.4,1.9),(4,42,4.6,2.0),(26,-8,5.4,2.4)]):tree(x,y,h+.6,r_,200+i)
cs=[(238,236,230),(116,186,178),(238,236,230),(222,196,120),(240,238,232)]
for i in range(6):
    y0=-26+i*11;w=10.4;c=np.array(cs[i%5],float);yy,zz=uv(y0,y0+w,0,3.6,1700*DEN);u=(yy-y0)%2.6;o=(np.abs(u-1.3)<.5)&(zz<2.5)&(zz>(0 if i%2 else 1.));add(np.c_[31+.2*o,yy,zz],np.where(o[:,None],np.array([70,74,70.]),c)*(1-.15*vnoise(yy+50,zz,.7,40))[:,None],1,(-1,0,0));quad((31,y0,0),(9,0,0),(0,0,3.6),1200*DEN,c,1,(0,-1,0));telha(30.5,3.5,35.5,5.4,y0,y0+w,1500)
P=np.concatenate(P).astype(np.float32);C=np.concatenate(C);K=np.concatenate(K);B=np.zeros(len(P),bool);B[:NB]=True;q=rng.permutation(len(P));P,C,K,B=P[q],C[q],K[q],B[q]
np.savez('almofala.npz',P=P,C=C,K=K,B=B);print(len(P)/1e6,NB/1e6,np.bincount(K))
