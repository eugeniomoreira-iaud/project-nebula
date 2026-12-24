import numpy as np
rng=np.random.default_rng(7)
P=[];C=[];K=[];N=[]
# classes: 0 chao 1 alvenaria 2 vegetacao 3 madeira/altar 4 telhado
SUN=np.array([-.45,-.62,.64]);SUN/=np.linalg.norm(SUN)
def vnoise(a,b,s,seed):
    r=np.random.default_rng(seed).random((257,257));x=(a/s)%256;y=(b/s)%256
    i=x.astype(int);j=y.astype(int);u=x-i;v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v)
    return (r[i,j]*(1-u)+r[i+1,j]*u)*(1-v)+(r[i,j+1]*(1-u)+r[i+1,j+1]*u)*v
def add(p,c,k,n,noise=.004,shade=1.0,amb=.62):
    p=np.asarray(p,np.float32);n=np.broadcast_to(np.asarray(n,np.float32),p.shape)
    c=np.broadcast_to(np.asarray(c,np.float32),p.shape)
    l=amb+(1-amb)*1.15*np.clip(n@SUN,0,1) if shade else np.ones(len(p))
    g=.93+.14*rng.random(len(p))
    P.append(p+rng.normal(0,noise,p.shape).astype(np.float32));C.append(np.clip(c*(l*g)[:,None],0,255).astype(np.uint8));K.append(np.full(len(p),k,np.uint8));N.append(np.array(n,np.float32))
def uv(u0,u1,v0,v1,d):
    n=int(abs((u1-u0)*(v1-v0))*d);return u0+(u1-u0)*rng.random(n),v0+(v1-v0)*rng.random(n)
def quad(o,a,b,d,c,k,n,**kw):
    o,a,b=map(lambda q:np.array(q,float),(o,a,b));m=int(np.linalg.norm(np.cross(a,b))*d)
    s,t=rng.random(m),rng.random(m);p=o+s[:,None]*a+t[:,None]*b
    cc=np.array(c,float)*(.9+.18*vnoise(p[:,0]+p[:,1]*.7+50,p[:,2]+p[:,1]*.5+50,.7,3))[:,None];add(p,cc,k,n,**kw)
def box(x0,x1,y0,y1,z0,z1,d,c,k,**kw):
    dx,dy,dz=x1-x0,y1-y0,z1-z0
    quad((x0,y0,z0),(dx,0,0),(0,0,dz),d,c,k,(0,-1,0),**kw);quad((x0,y1,z0),(dx,0,0),(0,0,dz),d,c,k,(0,1,0),**kw)
    quad((x0,y0,z0),(0,dy,0),(0,0,dz),d,c,k,(-1,0,0),**kw);quad((x1,y0,z0),(0,dy,0),(0,0,dz),d,c,k,(1,0,0),**kw)
    quad((x0,y0,z1),(dx,0,0),(0,dy,0),d,c,k,(0,0,1),**kw)
CAL=np.array([238,231,214.]);OCRE=np.array([206,150,72.]);AZ=np.array([52,92,120.]);PED=np.array([176,160,138.])
def arch(x,z,cx,z0,w,h):  # signed: inside opening
    r=w/2;zc=z0+h-r;return (abs(x-cx)<r)&(z>=z0)&((z<zc)|((x-cx)**2+(z-zc)**2<r*r))
def pedh(x):
    a=abs(x)/6;h=11.3+np.where(a<.34,3.6+.75*np.sqrt(np.clip(1-(a/.34)**2,0,1)),np.where(a<.62,3.6-2.0*np.sin((a-.34)/.28*np.pi/2)**1.4,1.6*(1-((a-.62)/.38))**.6+0.0*a))
    return h
def facade(d):
    x,z=uv(-10,10,0,15.8,d);ax=abs(x)
    ok=np.where(ax<6,z<pedh(x),z<15.6)
    bell=arch(x,z,8,12.3,1.6,2.7)|arch(x,z,-8,12.3,1.6,2.7);ok&=~bell
    x,z,ax=x[ok],z[ok],ax[ok];dep=np.zeros(len(x));c=np.tile(CAL,(len(x),1))
    def st(m,dd,col):
        dep[m]=dd; c[m]=col
    st(ax>6,.12,CAL)
    st(abs(ax-6.3)<.3,.28,OCRE);st(abs(ax-9.7)<.3,.28,OCRE);st((abs(ax-2.35)<.22)&(z<11),.16,OCRE)
    for zz,h,o in((0,.7,.2),(5.6,.4,.36),(10.95,.5,.46)):st((z>=zz)&(z<zz+h),o,OCRE if zz else PED)
    st((ax>6)&(z>15.15),.46,OCRE);st((ax>6)&(z>11.7)&(z<11.95),.3,OCRE)
    m=(ax<6)&(z>11.4)&(z>pedh(x)-.38);st(m,.3,OCRE)
    ops=[(0,.0,2.3,4.4),(3.95,.0,1.5,3.6),(-3.95,.0,1.5,3.6),(0,6.6,1.6,3.0),(3.95,6.6,1.4,2.8),(-3.95,6.6,1.4,2.8),(8,6.8,1.1,2.2),(-8,6.8,1.1,2.2),(8,1.6,.9,1.9),(-8,1.6,.9,1.9)]
    for cx,z0,w,h in ops:
        st(arch(x,z,cx,z0-.0 if z0==0 else z0-.25,w+.5,h+.25+(0 if z0==0 else .25)),.2,PED)
        i=arch(x,z,cx,z0,w,h);u=(x-cx)/w
        slat=(np.abs((z-z0)%0.62-.31)<.24)&(np.abs(np.abs(u)-.25)<.19)
        dep[i]=-.38+.06*slat[i];c[i]=AZ*np.where(slat[i],1.12,.8)[:,None]
    r=np.hypot(x,z-13.1);st((r<1.0),.2,OCRE);i=r<.72;dep[i]=-.3;c[i]=(60,70,78)
    pet=(r<.72)&(np.abs(np.sin(np.arctan2(z-13.1,x)*3))<.16);dep[pet]=-.05;c[pet]=PED
    # manchas
    s=vnoise(x+30,z*.35+9,.55,5)*vnoise(x+3,z+3,1.9,6);c*=(1.04-.34*s*np.clip((z%5.6)/5.6+.35,0,1))[:,None]
    wet=np.clip((1.5-z)/1.5,0,1)*vnoise(x+9,z+1,.6,8);c*=(1-.35*wet)[:,None]
    return x,z,dep,c
x,z,dep,c=facade(9000)
n=np.zeros((len(x),3));n[:,1]=-1
add(np.c_[x,-dep,z],c,1,n,noise=.0035)
FAC=(0,len(x))
# ombreiras das aberturas e laterais dos relevos
def reveal(cx,z0,w,h,yy0,yy1,col,sx=None):
    r=w/2;zc=z0+h-r;Ls=2*(zc-z0)+np.pi*r;m=int(Ls*(yy1-yy0)*9000);t=rng.random(m)*Ls;y=yy0+(yy1-yy0)*rng.random(m);a=zc-z0
    x=np.where(t<a,cx-r,np.where(t>Ls-a,cx+r,cx-r*np.cos((t-a)/r)));z=np.where(t<a,z0+t,np.where(t>Ls-a,z0+Ls-t,zc+r*np.sin(np.clip((t-a)/r,0,np.pi))))
    n=np.c_[np.sign(cx-x),0*x,-.4*(z>zc)];add(np.c_[x,y,z],col,1,n,amb=.7)
for cx,z0,w,h in [(0,.0,2.3,4.4),(3.95,.0,1.5,3.6),(-3.95,.0,1.5,3.6),(0,6.6,1.6,3.0),(3.95,6.6,1.4,2.8),(-3.95,6.6,1.4,2.8),(8,6.8,1.1,2.2),(-8,6.8,1.1,2.2),(8,1.6,.9,1.9),(-8,1.6,.9,1.9)]:reveal(cx,z0,w,h,-.2,.4,PED)
for cx in(-8,8):reveal(cx,12.3,1.6,2.7,-.12,.3,CAL)
for xe in(6.0,6.6,9.4,10,2.13,2.57):
    for s_ in(-1,1):quad((s_*xe,-.3,0),(0,.3 if xe not in(10,) else .3,0),(0,0,15.6 if xe>5 else 11),6000,OCRE*.86,1,(s_,0,0))
# espessuras de relevo (faces laterais aproximadas)
for zz,o in((5.6,.36),(6.0,.36),(10.95,.46),(11.45,.46)):quad((-10,-o,zz),(20,0,0),(0,o,0),4000,OCRE*.8,1,(0,0,1 if zz in(6.0,11.45) else -1))
# torres: faces laterais e traseira + coruchéu
for s in(-1,1):
    for xx,nn in((s*10,s),(s*6,-s)):
        z0=0 if abs(xx)==10 else 9.5
        yy,zz=uv(0,4,z0,15.6,4500);m=~arch(yy,zz,2,12.3,1.6,2.7);yy,zz=yy[m],zz[m]
        c=np.where((zz>15.15)[:,None]|((zz>10.95)&(zz<11.45))[:,None]|(np.minimum(yy,4-yy)<.35)[:,None],OCRE,CAL)*(1-.25*vnoise(yy+20,zz*.4,.6,11))[:,None]
        add(np.c_[np.full(len(yy),xx),yy,zz],c,1,(nn,0,0))
    xx,zz=uv(s*6,s*10,9.5,15.6,4500);m=~arch(xx,zz,s*8,12.3,1.6,2.7);add(np.c_[xx[m],np.full(m.sum(),4.),zz[m]],CAL*.95,1,(0,1,0))
    quad((s*6,0,12.2),(s*4,0,0),(0,4,0),3000,PED*.8,1,(0,0,1))
    # coruchéu bulboso
    t,a=rng.random(330000),rng.random(330000)*2*np.pi;h=t*4.6;r=2.0*np.clip(1-t,0,1)**.75*(1+.28*np.sin(t*np.pi*1.25))
    e=np.maximum(np.abs(np.cos(a)),np.abs(np.sin(a)));q=1-.0*e;rr=r/np.where(True,e**.55,1)
    add(np.c_[s*8+rr*np.cos(a),2+rr*np.sin(a),15.6+h],np.where((np.abs((t*9)%1-.5)<.07)[:,None],OCRE,CAL),1,np.c_[np.cos(a),np.sin(a),np.full(len(a),.45)]/1.1)
    # sino
    t,a=rng.random(30000),rng.random(30000)*2*np.pi;r=.25+.33*(1-t)**1.6;add(np.c_[s*8+r*np.cos(a),2+r*np.sin(a),13+t*.95],(120,96,52),3,np.c_[np.cos(a),np.sin(a),0*a])
    box(s*8-.05,s*8+.05,1.95,2.05,20.1,21.3,30000,(70,70,74),1);box(s*8-.35,s*8+.35,1.95,2.05,20.8,20.9,30000,(70,70,74),1)
box(-.07,.07,-.05,.09,15.6,17.3,30000,(70,70,74),1);box(-.5,.5,-.05,.09,16.6,16.74,30000,(70,70,74),1)
# frontão: verso
xx,zz=uv(-6,6,9,15.8,3000);m=zz<pedh(xx);add(np.c_[xx[m],np.full(m.sum(),.8),zz[m]],CAL*.85,1,(0,1,0))
# nave externa e interna
L=26
for s in(-1,1):
    for xx,nn,top,col in((s*6,s,9.6,CAL),(s*5.1,-s,9.0,np.array([232,222,198.]))):
        yy,zz=uv(4 if nn==s else .8,L,0,top,4200 if nn==s else 9000)
        win=np.zeros(len(yy),bool);fr=win.copy()
        for y0 in(8,13,18,23):win|=arch(yy,zz,y0,5.2,1.3,2.5);fr|=arch(yy,zz,y0,4.95,1.8,3.0)
        dr=arch(yy,zz,15.5,0,1.7,3.3);
        c=np.where((fr|(zz>top-.4)|(zz<.5))[:,None],OCRE if nn==s else np.array([120,146,150.]),col)*(1-.22*vnoise(yy+20,zz*.5,.8,12+int(nn>0)))[:,None]
        m=~win&~dr;add(np.c_[np.full(m.sum(),xx),yy[m],zz[m]],c[m],1,(nn,0,0),amb=.62 if nn==s else .85)
    for y0 in(8,13,18,23):quad((s*5.1,y0-.65,5.2),(s*.9,0,0),(0,0,2.0),3500,CAL*.9,1,(0,1,0));quad((s*5.1,y0-.65,5.2),(s*.9,0,0),(0,1.3,0),3500,CAL,1,(0,0,1))
# verga interna da fachada, coro
xx,zz=uv(-5.1,5.1,0,9.0,3500);m=~(arch(xx,zz,0,0,2.3,4.4)|arch(xx,zz,0,6.6,1.6,3)|arch(xx,zz,3.95,6.6,1.4,2.8)|arch(xx,zz,-3.95,6.6,1.4,2.8));add(np.c_[xx[m],np.full(m.sum(),.8),zz[m]],CAL*.95,1,(0,1,0),amb=.85)
WOOD=np.array([128,82,46.])
quad((-5.1,.8,4.7),(10.2,0,0),(0,3.8,0),5000,WOOD,3,(0,0,1),amb=.9);quad((-5.1,.8,4.45),(10.2,0,0),(0,3.8,0),5000,WOOD*.8,3,(0,0,-1),amb=.9)
xx,zz=uv(-5.1,5.1,4.7,5.75,16000);m=(np.abs(xx%.24-.12)<.045)|(zz>5.62)|(zz<4.8);add(np.c_[xx[m],np.full(m.sum(),4.6),zz[m]],WOOD*1.15,3,(0,-1,0),amb=.9)
for cx in(-3,3):
    t,a=rng.random(60000),rng.random(60000)*2*np.pi;add(np.c_[cx+.16*np.cos(a),4.4+.16*np.sin(a),t*4.45],WOOD,3,np.c_[np.cos(a),np.sin(a),0*a],amb=.9)
# parede do arco-cruzeiro
xx,zz=uv(-5.1,5.1,0,11.0,4500);m=~arch(xx,zz,0,0,5.6,7.6)&(zz<9.0+2.0*np.sqrt(np.clip(1-(xx/5.1)**2,0,1)))
g=arch(xx,zz,0,0,6.6,8.1);c=np.where(g[:,None],OCRE*1.05,CAL);add(np.c_[xx[m],np.full(m.sum(),L-.02),zz[m]],c[m],1,(0,-1,0),amb=.85)
for s in(-1,1):box(s*4.2-.75,s*4.2+.75,L-.9,L-.05,0,1.05,6000,(214,200,170),3,amb=.9)
for s in(-1,1):
    xx,zz=uv(s*4.2-.8,s*4.2+.8,1.05,4.9,12000);u=(xx-s*4.2)/.8;m=zz<4.2+.7*np.sqrt(np.clip(1-u*u,0,1));cc=np.where((np.abs(np.abs(u)-.72)<.16)[:,None]|(np.abs(zz%1.2-.6)<.1)[:,None],np.array([214,170,74.]),np.array([90,60,44.]));add(np.c_[xx[m],np.full(m.sum(),L-.3),zz[m]],cc[m],3,(0,-1,0),amb=.92)
# forro abobadado
yy,a=uv(.8,L,0,np.pi,60000/3.14);add(np.c_[5.1*np.cos(a),yy,9.0+2.0*np.sin(a)],np.where((np.abs(yy%2.1-1.05)<.12)[:,None],np.array([96,128,136.]),np.array([222,212,188.])),3,np.c_[-np.cos(a),0*a,-np.sin(a)],amb=.88)
# capela-mor
M=34
for s in(-1,1):
    quad((s*3.6,L,0),(0,M-L,0),(0,0,7.6),4500,CAL,1,(-s,0,0),amb=.85);quad((s*4.4,L,0),(0,M-L+.8,0),(0,0,8.0),4000,CAL,1,(s,0,0))
yy,a=uv(L,M,0,np.pi,16000/3.14);add(np.c_[3.6*np.cos(a),yy,7.6+1.5*np.sin(a)],(222,206,170),3,np.c_[-np.cos(a),0*a,-np.sin(a)],amb=.88)
quad((-4.4,M+.8,0),(8.8,0,0),(0,0,9),3500,CAL*.95,1,(0,1,0))
xx,zz=uv(-3.6,3.6,0,9,26000);m=zz<7.6+1.45*np.sqrt(np.clip(1-(xx/3.6)**2,0,1));xx,zz=xx[m],zz[m]
col=np.abs(np.abs(xx)-2.5)<.28;col|=np.abs(np.abs(xx)-1.6)<.22;nich=arch(xx,zz,0,2.4,1.9,4.0);ent=(np.abs(zz-6.7)<.25)|(np.abs(zz-2.1)<.2)
d=.25+.3*col+.45*ent-.6*nich+.06*np.sin(zz*9)*col;au=np.array([216,168,66.]);c=np.where((col|ent)[:,None],au*1.08,np.array([198,186,160.]));c=np.where(nich[:,None],np.array([70,98,120.]),c)
add(np.c_[xx,M-d,zz],c,3,(0,-1,0),amb=.95)
box(-1.5,1.5,M-2.4,M-1.5,.45,1.5,14000,(226,214,186),3,amb=.92);box(-3.6,3.6,L+2.5,M,.0,.45,5000,PED,1,amb=.9)
# piso interno e bancos
xx,yy=uv(-5.1,5.1,.8,L,5200);ch=((np.floor(xx/.4)+np.floor(yy/.4))%2)[:,None];add(np.c_[xx,yy,0*xx+.02],np.where(ch>0,np.array([176,120,82.]),np.array([150,98,66.])),0,(0,0,1),amb=.9)
quad((-3.6,L,.03),(7.2,0,0),(0,3,0),5000,(166,150,126),0,(0,0,1),amb=.9)
for s in(-1,1):
    for y0 in np.arange(6.5,23,1.25):
        a,b=(.9,4.4);x0=s*a if s>0 else -b;box(x0,x0+3.5,y0,y0+.42,.42,.48,5000,WOOD*1.05,3,amb=.92);quad((x0,y0+.44,.45),(3.5,0,0),(0,.08,.55),6000,WOOD,3,(0,-1,0),amb=.92)
# telhado
def roof(hw,y0,y1,ze,zr,d):
    for s in(-1,1):
        t,yy=uv(0,1,y0,y1,d*np.hypot(hw,zr-ze));rip=np.sin(yy*2*np.pi/.26);row=(t*hw/.42)%1
        z_=ze+(zr-ze)*(1-t)+.05*rip-.03*row
        c=np.array([176,92,58.])*(.78+.3*(rip*.5+.5)-.12*(row>.88)+.3*(vnoise(t*30+4,yy+4,.5,21)-.5))[:,None]
        n=np.array([s*(zr-ze),0,hw]);n=n/np.linalg.norm(n);add(np.c_[s*t*hw,yy,z_],c,4,n)
roof(6.6,.9,L+.4,9.5,12.9,5200);roof(5.0,L+.4,M+1.2,7.9,10.6,5000)
# corpos laterais baixos
for s in(-1,1):
    x0=s*6;quad((s*9.4,8,0),(0,18,0),(0,0,3.8),3500,CAL,1,(s,0,0));quad((x0,8,0),(s*3.4,0,0),(0,0,4.2),3500,CAL,1,(0,-1,0));quad((x0,26,0),(s*3.4,0,0),(0,0,4.2),3500,CAL,1,(0,1,0))
    t,yy=uv(0,1,7.7,26.3,4600*3.9);rip=np.sin(yy*2*np.pi/.26);add(np.c_[x0+s*t*3.9,yy,4.95-1.2*t+.05*rip],np.array([172,90,58.])*(.8+.3*(rip*.5+.5))[:,None],4,(s*.3,0,.95))
NB=sum(map(len,P))
# adro e praça
for i in range(4):box(-7-.45*i,7+.45*i,-1.2-.45*i-.45,-.3,-.16*(i+1),-.16*i,3500,PED*1.05,0)
xx,yy=uv(-46,46,-46,60,900);m=~((np.abs(xx)<6)&(yy>0)&(yy<M+.8));xx,yy=xx[m],yy[m];r=np.hypot(xx,yy)
path=(np.abs(xx)<3.4)&(yy<0);jo=(np.abs(xx%1.2-.6)>.56)|(np.abs(yy%1.2-.6)>.56);c=np.where(path[:,None],np.array([196,180,150.]),np.array([188,160,122.]));gr=(np.abs(xx)>12)&(vnoise(xx+60,yy+60,5,31)>.45);c=np.where(gr[:,None],np.array([122,130,72.]),c)
c=c*np.where(jo&~gr,.82,1)[:,None]*(.82+.34*vnoise(xx+60,yy+60,1.3,32))[:,None];keep=rng.random(len(xx))<np.clip(1.5-r/52,.12,1)
z_=-.64+.12*(vnoise(xx+60,yy+60,7,33)-.5);add(np.c_[xx,yy,z_][keep],c[keep],0,(0,0,1),noise=.012)
# cruzeiro
for i in range(3):box(-1.6+.4*i,1.6-.4*i,-17.6+.4*i,-14.4-.4*i,-.6+.35*i,-.25+.35*i,5000,PED,1)
box(-.16,.16,-16.16,-15.84,.4,5.6,9000,PED*.95,1);box(-1.15,1.15,-16.12,-15.88,4.1,4.4,9000,PED*.95,1)
# carnaúbas
def palm(x,y,h,sd):
    r=np.random.default_rng(sd);t=r.random(26000);a=r.random(26000)*2*np.pi;rr=.17+.012*np.sin(t*h*14)+.07*(1-t)**6;bx=x+.35*np.sin(t*1.6+sd)
    add(np.c_[bx+rr*np.cos(a),y+rr*np.sin(a),-.6+t*h],(132,116,96),2,np.c_[np.cos(a),np.sin(a),0*a]);top=np.array([x+.35*np.sin(1.6+sd),y,-.6+h])
    for i in range(46):
        az=r.random()*2*np.pi;el=r.uniform(-.75,1.35);dv=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)]);sdv=np.array([-np.sin(az),np.cos(az),0]);
        m=2600;s=r.random(m)**.8;w=np.round(r.uniform(-1,1,m)*8)/8;L1=.95;leaf=np.maximum(0,s-.45)/.55
        ang=w*1.15;q=top+dv*(L1*np.minimum(s,.45)/.45)[:,None]+(dv*np.cos(ang)[:,None]+sdv*np.sin(ang)[:,None])*(leaf*1.0)[:,None];q[:,2]-=.35*leaf**2
        add(q,np.array([96,128,66.])*r.uniform(.7,1.2),2,(0,0,1),noise=.012,amb=.75)
def tree(x,y,h,rad,sd):
    r=np.random.default_rng(sd);t,a=r.random(12000),r.random(12000)*2*np.pi;add(np.c_[x+.22*np.cos(a),y+.22*np.sin(a),-.6+t*h*.55],(98,78,58),2,np.c_[np.cos(a),np.sin(a),0*a])
    for i in range(26):
        o=r.normal(0,1,3);o/=np.linalg.norm(o);o=np.array([x,y,h*.72])+o*np.array([rad,rad,rad*.55])*r.uniform(.3,.8);m=9000;d=r.normal(0,1,(m,3));d/=np.linalg.norm(d,axis=1)[:,None];d*=(rad*.42*r.uniform(.75,1.05,m))[:,None];n=d/np.linalg.norm(d,axis=1)[:,None]
        add(o+d,np.array([84,112,58.])*r.uniform(.75,1.2),2,n,noise=.05,amb=.5)
for i,(x,y,h) in enumerate([(-15,-7,9.5),(-19,3,11),(16,-5,10.4),(20,6,8.8),(-24,-14,10),(25,-15,11.3),(-17,20,10.2),(18,26,11)]):palm(x,y,h,100+i)
for i,(x,y,h,r_) in enumerate([(-28,12,8,3.6),(29,14,8.6,3.9),(-26,34,9,4),(24,38,8,3.6),(-33,-6,7,3)]):tree(x,y,h,r_,200+i)
# casario
cs=[(214,170,96),(150,176,166),(222,206,170),(196,128,96),(178,190,200),(226,196,130)]
for s in(-1,1):
    for i in range(7):
        y0=-34+i*8.2;w=7.8;c=np.array(cs[(i+(s>0)*3)%6],float);X=s*39;yy,zz=uv(y0,y0+w,-.6,4.4,1500);u=(yy-y0)%2.6;o=(np.abs(u-1.3)<.5)&(zz<2.1)&(zz>(-.6 if (int(i)%2==0) else .4));cc=np.where(o[:,None],np.array([84,66,52.]),c);cc=np.where((zz>4.0)[:,None],CAL,cc);add(np.c_[X+s*.2*o,yy,zz],cc*(1-.2*vnoise(yy+50,zz,.7,40))[:,None],1,(-s,0,0))
        t,yy=uv(0,1,y0,y0+w,1200*4);add(np.c_[X+s*t*5,yy,4.4+1.5*np.minimum(t,1-t)*2],np.array([168,90,60.])*(.8+.3*(np.sin(yy*24)*.5+.5))[:,None],4,(-s*.4,0,.9))
P=np.concatenate(P).astype(np.float32);C=np.concatenate(C);K=np.concatenate(K);N=np.concatenate(N)
B=np.zeros(len(P),bool);B[:NB]=True
# sombra de varredura: falhas de densidade
q=rng.permutation(len(P));P,C,K,B,N=P[q],C[q],K[q],B[q],None
np.savez('cloud.npz',P=P,C=C,K=K,B=B);print(len(P),NB,np.bincount(K))
