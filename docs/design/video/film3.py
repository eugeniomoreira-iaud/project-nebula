import sys
_a=sys.argv[1:];sys.argv=['x','Z'];exec(open('film2.py').read().split('\nf,D=F[w]')[0])
w=_a[0];ST=[float(x) for x in _a[1:]];FE=H('#A81F0D');AR=H('#E1CE7A');BEI=np.array((214,200,164.),np.float32)
S=lambda t,a,b:float(sm((t-a)/(b-a)));V=lambda t,a,b,f=CAM:float(f(cl((t-a)/(b-a))))
def init():
    global P,C,K,B,U,LU
    d=np.load('cloud.npz');U0=np.random.default_rng(1).random(len(d['B']),dtype=np.float32);k=U0<.42;K=d['K'][k];a.init();P,C,B,U=a.P,a.C,a.B,a.U
    LU=(C@np.array([.3,.59,.11],np.float32)/255.).astype(np.float32)
class Pose:
    def __init__(s,eye,tgt,fov,sh):
        v=np.array(eye,float)-tgt;s.d=np.linalg.norm(v);s.az=np.arctan2(v[1],v[0]);s.el=np.arcsin(v[2]/s.d);s.t=np.array(tgt,float);s.w=s.d*np.tan(np.radians(fov/2));s.sh=np.array(sh,float)
def mp(p,q,k):
    r=object.__new__(Pose);r.d=np.exp(np.log(p.d)*(1-k)+np.log(q.d)*k)
    for n in('az','el','t','w','sh'):setattr(r,n,getattr(p,n)*(1-k)+getattr(q,n)*k)
    return r
def cam(p,daz=0.,z=1.):
    e=p.t+p.d*np.array((np.cos(p.el)*np.cos(p.az+daz),np.cos(p.el)*np.sin(p.az+daz),np.sin(p.el)));return Cam(e,p.t,2*np.degrees(np.arctan(p.w*z/p.d)),W=1080,H=1920,shift=tuple(p.sh))
def cm(c,col,k):  # mistura cor(uint8/float N,3) com alvo por ponto/escalar
    if np.isscalar(k):
        if k<=0:return c
    return (c*(1-k)+col*k)
u8=lambda x:np.clip(x,0,255).astype(np.uint8)
flat=lambda col,lu,lo=.45,hi=.62:np.asarray(col,np.float32)*(lo+hi*lu)[:,None]
def dots(b,u,dst):
    e=float(bez(.45,0,.35,1)(cl(u)));r=np.clip((e*1.75-DLY*.75),0,1)**1.15*QQ*.78;k=(np.clip(r-DD+.5,0,1)*(r>0))[:,:,None];return (b*(1-k)+dst*k).astype(np.uint8)
def seg(img,a_,b_,col,wd,e=1.,al=1.):
    if e<=0 or al<=0:return
    a_=np.array(a_,float);b_=a_+(np.array(b_,float)-a_)*e;o=img.copy();cv2.line(o,tuple(int(v*16) for v in a_),tuple(int(v*16) for v in b_),tuple(map(float,col)),wd,cv2.LINE_AA,4);cv2.addWeighted(o,al,img,1-al,0,img)
def dot(img,p,r,col,al=1.):
    if r<=0 or al<=0:return
    o=img.copy();cv2.circle(o,(int(p[0]*16),int(p[1]*16)),int(r*16),tuple(map(float,col)),-1,cv2.LINE_AA,4);cv2.addWeighted(o,al,img,1-al,0,img)
def zoom(i,z,c=(540,1100)):return i if z==1 else cv2.warpAffine(i,np.float32([[z,0,c[0]*(1-z)],[0,z,c[1]*(1-z)]]),(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
DK=dict(fg=TT,ac=FE)
P1=Pose((-25,-43,9),(0,4,9.6),31,(0,210));P2=Pose((-30,-40,11),(-1,6,9.6),35,(0,170));P6=Pose((-36,-46,24),(0,9,9.5),35,(0,190));P7=Pose((36,-34,19),(-3,11.5,7.5),31,(0,190));P8=Pose((-50,-46,30),(0,7,5),34,(0,170));P9=Pose((-25,-43,8),(0,4,9.4),31,(0,230));P10=Pose((0,-200,9.6),(0,0,9.6),2*np.degrees(np.arctan(13.17/200)),(-40,150));P11=Pose((-25,-43,8),(0,4,9.4),31,(0,240));P12=Pose((-52,-58,50),(0,5,3),36,(0,150));P15=Pose((-34,-46,15),(-1,7,13.6),37,(-70,190))
CUT=.45  # duracao do pontilhado de saida
class Scene:
    dur=4.;tag='';ti='';z=92;bg='cr';t0=.35;out=None;wipe=None
    def __init__(s):
        s.fg=TT if s.bg=='cr' else CR;s.T=Tag(s.tag,col=TF if s.bg=='cr' else DA);s.Wd=Words(s.ti,80,240,s.z,t0=s.t0,col=s.fg) if s.ti else None;s.o=s.dur-.42 if s.out is None else s.out;s.setup()
    def setup(s):pass
    def ov(s,i,t):pass
    tin=.05
    def frame(s,t):
        i=np.ascontiguousarray(s.pic(t)).copy();s.T.draw(i,t,s.tin,s.o)
        if s.Wd:s.Wd.draw(i,t,s.o)
        s.ov(i,t)
        if s.wipe and t>s.dur-CUT:i=dots(i,(t-s.dur+CUT)/(CUT-1/30),PAD[s.wipe])
        return i
R=lambda c,p,cc,bg='cr',**k:render(c,p,u8(cc),PAD[bg] if isinstance(bg,str) else bg,ss=2,**k)
class S2(Scene):
    dur=4.2;tag='#NUVEMDEPONTOS';ti='Nuvens grandes não cabem na memória.';bg='tt'
    def setup(s):
        s.p=P[a.b];s.c=C[a.b].astype(np.float32);s.lo,s.hi=np.array((-11,-1.2,-.62)),np.array((.5,13,8.2));s.d=np.linalg.norm(np.maximum(np.maximum(s.lo-s.p,s.p-s.hi),0),axis=1).astype(np.float32);s.D=flat(DA,LU[a.b],.35,.75);s.k1=Chip('Memória do computador','cpu');s.k2=Chip('Isto fica de fora','stack')
    def pic(s,t):
        c=cam(mp(P1,P2,V(t,0,1.6)),.05*V(t,.5,4.2,IO));k=sm((V(t,1.5,3.0,IO)*26-s.d)/2.5)*(s.d>.02);i,Z=R(c,s.p,s.c*(1-k[:,None])+s.D*k[:,None],'tt',ps=.03,edl=9,minr=.55);e=float(spr(t-.7,.75,9));al=S(t,.7,1.);s.q=c.proj([(-11,-1.2,8.2),(0,.5,12.9),(-11,-1.2,-.62)])[:,:2]
        if al>0:m=(s.lo+s.hi)/2;h=(s.hi-s.lo)*(1.25-.25*e);i=edges(np.ascontiguousarray(i),c,[m-h/2],h,al,Z,5,.4,WH)
        return i
    def ov(s,i,t):s.k1.draw(i,t,1.1,s.o,None,80,1560,TT);s.k2.draw(i,t,2.3,s.o,s.q[1],620,560,TT)
class S3(Scene):
    # continua: parte do ultimo quadro da S2, gira ate a fachada, varre, devolve o detalhe e chega na camera da S4
    dur=5.6;tag='#NUVEMDEPONTOS';ti='Reduzir antes de olhar custa detalhe.';bg='tt';t0=.45;out=4.1
    def setup(s):
        s.two=S2();s.P3=Pose((-5,-58,7),(0,6,9.8),25,(0,190));w=float(CAM(.25/2.1));an=np.radians(11*(.25/6)*float(sm(.25/1.5)));e=mix((-25,-43,9),(-60,-60,42),w);e=(e[0]*np.cos(an)-e[1]*np.sin(an),e[0]*np.sin(an)+e[1]*np.cos(an),e[2]);s.P4=Pose(e,mix((0,4,9.6),(0,16,9.5),w),31+7*w,(0,210))
        g=~B&(np.abs(P[:,0])<70);s.gp,s.gc,s.gu=P[g],C[g].astype(np.float32),U[g]
        s.u=U[a.b];s.a=Chip('Reduzida','stack');s.b=Chip('Completa','cube')
    def pic(s,t):
        q=mp(P2,s.P3,V(t,0,1.7,IO));daz=.05*(1-V(t,0,1.7,IO))+.05*V(t,1.2,4.6,IO)
        if t>4.05:k=V(t,4.05,5.6,bez(.5,0,.3,1));q=mp(s.P3,s.P4,k);daz*=1-k
        c=cam(q,daz);y=s.two;B0=bgmix(float(sm((t-5.35)/.8)));g=S(t,.15,1.1)*(1-S(t,4.3,5.2));k=sm(26./2.5-y.d/2.5)*(y.d>.02)*(1-S(t,0,.7));cc=y.c*(1-k[:,None])+y.D*k[:,None] if t<.7 else y.c
        gc=s.gc*g+TT*(1-g)
        X=-8+548*(V(t,1.0,2.7,IO)-V(t,3.95,4.85,IO));x=int(round(X))
        p=y.p if g<.02 else np.r_[y.p,s.gp];cq=cc if g<.02 else np.r_[cc,gc];i,Z=render(c,p,u8(cq),B0,ps=.03+.004*S(t,0,1.),ss=2,edl=9,minr=.55);i=np.ascontiguousarray(i).copy()
        if t<.45:
            m=(y.lo+y.hi)/2;h=(y.hi-y.lo)*(1+.18*S(t,0,.45));i=edges(i,c,[m-h/2],h,1-S(t,.02,.42),Z,5,.4,WH)
        if x>0:
            m=s.u<.0052;n=s.gu<.0095;r_=render(c,np.r_[y.p[m],s.gp[n]] if g>.02 else y.p[m],u8(np.r_[y.c[m],gc[n]] if g>.02 else y.c[m]),B0,ps=.085,ss=2,edl=0)[0];i[:,:x]=r_[:,:x]
        if x>-6:
            h=int(1360*V(t,.8,1.5)*(1-V(t,4.3,4.85,IN)))
            if h>0:cv2.rectangle(i,(max(x-2,0),1920-h),(x+2,1920),(255,255,255),-1)
        return i
    def ov(s,i,t):s.a.draw(i,t,2.35,3.85,None,80,1420,TT);s.b.draw(i,t,2.55,3.85,None,590,1420,TT)
class S4(Scene):
    dur=6.;tag='#COMOFUNCIONA';ti='O Nebula divide | a nuvem em blocos.';z=104;bg='tf'
    def setup(s):blocks()
    def pic(s,t):return scB(t+.25)[0]
class S5(Scene):
    dur=6.1;t0=.95;I=1.1;tag='#COMOFUNCIONA';ti='Só carrega o que a câmera vê.';bg='tf';wipe='cr';out=5.4
    # continua: recolhe os blocos da S4 e sobe ate a vista geral; depois abre o campo da camera
    def setup(s):
        blocks();an=np.radians(11*(6.25/6));e=np.array((-60,-60,42.));e=(e[0]*np.cos(an)-e[1]*np.sin(an),e[0]*np.sin(an)+e[1]*np.cos(an),e[2]);s.P4=Pose(e,(0,16,9.5),38,(0,210));s.P5=Pose((-66,-52,62),(-3,-3,1),40,(20,120))
        s.o1=(E1*.34).astype(np.float32);s.o2=(E2*.44).astype(np.float32);s.bp=P[a.b];s.bc=C[a.b].astype(np.float32);s.bd=(TF*.9+CR*(.1*LU[a.b])[:,None]).astype(np.float32);g=~a.b&(np.abs(P[:,0])<44)&(U<.6);s.gp=P[g];s.gd=(TF*.9+CR*(.1*LU[g])[:,None]).astype(np.float32)
        s.tv=np.array((0,10,7.));s.m=np.abs(P[:,0])<44;s.p=P[s.m];s.l=LU[s.m];s.u=U[s.m];s.pal=np.array([CR,DA,TQ],np.float32);s.L=[tm(x,'Outfit-Medium',36) for x in('Perto','Médio','Longe')];s.k=Chip('Câmera','camera')
    def entra(s,t):
        k=V(t,.05,1.65,IO);c=cam(mp(s.P4,s.P5,k),-.05*k+np.radians(11/6)*(t-t*t/3.3)*(1-k));z=1-V(t,0,1.15,FLOW);o1,o2=s.o1*z,s.o2*z;d=S(t,.35,1.4);g=S(t,.3,1.3);p=s.bp+o1[I1]+o2[I2];cc=s.bc*(1-d)+s.bd*d
        if g>0:p=np.r_[p,s.gp];cc=np.r_[cc,TF*(1-g)+s.gd*g]
        i,Z=R(c,p,cc,'tf',ps=.034+.016*k,edl=9-4*k,minr=.55+.45*k);i=np.ascontiguousarray(i);al=.95*(1-S(t,0,.55))
        return edges(i,c,(M2+o1[PA]+o2)[V2],9.,al,Z,2,.1) if al>.01 else i
    def pic(s,t):
        if t<1.4:return s.entra(t)
        i=s.geral(t-s.I);k=S(t,1.4,1.65)
        return i if k>=1 else cv2.addWeighted(s.entra(t),1-k,i,k,0)
    def geral(s,t):
        ev=np.array(mix((-32,-42,3.6),(-25,-32.5,3.),V(t,.7,4.6,IO)));d=(s.tv-ev)/np.linalg.norm(s.tv-ev);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);q=s.p-ev.astype(np.float32);D=q@d.astype(np.float32);op=.25+.75*V(t,.35,1.3);th,tv=np.tan(np.radians(25))*op,np.tan(np.radians(17))*op
        f=(D>1)&(np.abs(q@r.astype(np.float32))<D*th)&(np.abs(q@u.astype(np.float32))<D*tv)&(D<74);lv=(D>=26).astype(np.int8)+(D>=46);kp=f&((lv==0)|((lv==1)&(s.u<.28))|((lv==2)&(s.u<.024)));o=~f&(s.u<.42);b=TF*.9+CR*.1*0
        cc=np.concatenate([s.pal[lv[kp]]*(.5+.62*s.l[kp])[:,None],TF*.9+CR*(.1*s.l[o])[:,None]]);c=cam(s.P5,.10*V(t,0,5,IO)-.05);i,Z=R(c,np.r_[s.p[kp],s.p[o]],cc,'tf',ps=.05,edl=5,minr=1.);i=np.ascontiguousarray(i);g=62*V(t,.35,1.3);s.K=[ev+g*(d+x*r*th+y*u*tv) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
        from r import line
        for e in s.K:line(i,c,ev,e,(255,255,255),4,Z,hid=.4,n=70)
        for k in range(4):line(i,c,s.K[k],s.K[(k+1)%4],(255,255,255),4,Z,hid=.4,n=70)
        s.e=c.proj(ev)[0][:2];dot(i,s.e,18*float(spr(t-.2,.6,12)),WH);return i
    def ov(s,i,t):
        x=80
        for k,(m,wd) in enumerate(s.L):
            v=(t-2.75-.16*k);e=float(spr(v,.7,12)) if v>0 else 0;al=cl(v*5)*(1-S(t,s.o,s.o+.25))
            if al>0:q=int(34*e);blit(i,np.ones((max(q,1),)*2,np.float32),x+17-q/2,480+17-q/2,(CR,DA,TQ)[k],al);blit(i,m,x+48-24,472-24,CR,al)
            x+=48+wd+44
        if t>1.9:s.k.draw(i,t,1.9,s.o,s.e,min(s.e[0]+70,1000-s.k.w),s.e[1]+50,TF)
class S6(Scene):
    dur=7.;tag='#REGISTRO';ti='Registrar levantamentos diferentes.'
    def setup(s):
        t=B&((K==4)|((P[:,2]>11.6)&(P[:,1]<34)));l=B&~t&(P[:,1]<36);s.pt,s.pl=P[t],P[l];s.ct,s.cl=C[t].astype(np.float32),C[l].astype(np.float32);s.ft,s.fl=flat(TF,LU[t],.55,.85),flat(BEI,LU[l]);s.ul=U[l];s.ut=U[t];s.a=Chip('Drone','camera',**DK);s.b=Chip('Laser terrestre','scan',**DK)
    def mv(s,q,k,dz,j):
        an=np.radians(-9*k+j);r=np.array([[np.cos(an),-np.sin(an),0],[np.sin(an),np.cos(an),0],[0,0,1]]);return ((np.asarray(q,float)-(0,14,0))@r.T+(0,14,0)+np.array((1.5*k+j*.12,0,7.2*k+dz))).astype(np.float32)
    def pic(s,t):
        k=1-V(t,3.3,4.7,FLOW);dz=5*(1-float(oe((t-.5)/1.3)));v=max(t-4.55,0);j=1.1*np.exp(-5.5*v)*np.sin(26*v);g=S(t,5.2,6.3);c=cam(P6,.10*V(t,0,7,IO)-.05);m=s.ul<S(t,-.1,.8)*1.01;top=t>.5
        p=[s.pl[m]];q=[cm(s.fl[m],s.cl[m],g)]
        if top:n=s.ut<S(t,.45,1.3)*1.01;p.append(s.mv(s.pt[n],k,dz,j));q.append(cm(s.ft[n],s.ct[n],g))
        i,Z=R(c,np.concatenate(p),np.concatenate(q),ps=.034,edl=10);i=np.ascontiguousarray(i);al=1-S(t,4.6,4.9);s.q=c.proj([s.mv([(-8,2,20.)],k,dz,0)[0],(-4,-.4,3.2)])[:,:2]
        for n,a_ in enumerate(((-10,-.3,11.7),(10,-.3,11.7),(-6.3,24,9.6))):
            u=t-1.9-.24*n;x,y=c.proj([a_,s.mv([a_],k,dz,j)[0]])[:,:2]
            if u>0:rr=15*float(spr(u,.55,14));seg(i,x,y,FE,6,oe((u-.1)/.4),al);dot(i,x,rr,FE,al);dot(i,y,rr if u>.12 else 0,FE,al)
        return i
    def ov(s,i,t):s.a.draw(i,t,1.3,3.3,s.q[0],80,560,CR);s.b.draw(i,t,.9,3.3,s.q[1],560,1560,CR)
def cap():
    r=np.random.default_rng(3);o=[]
    for y0,y1,z0,z1 in((-.2,1.,5.06,6.95),(0,1.,8.06,12.85),(1.,4.4,3.98,4.16),(1.,17.45,9.55,9.78),(17.45,18.2,6.3,10.1),(18.2,29.2,7.75,7.88),(18.2,30.,8.45,8.66),(29.2,30.4,0,2.6),(29.2,30.4,5.95,8.8),(30.2,30.4,2.6,5.95),(-.3,30.4,-.35,0)):n=int((y1-y0)*(z1-z0)*9000)+900;o.append(np.c_[np.full(n,.02),y0+(y1-y0)*r.random(n),z0+(z1-z0)*r.random(n)])
    return np.concatenate(o).astype(np.float32)
class S7(Scene):
    dur=4.5;tag='#MEDIÇÃO';ti='Cortar e medir.'
    def setup(s):m=B&(P[:,1]<36);s.p=P[m];s.c=C[m].astype(np.float32);s.x=s.p[:,0];s.cp=cap();s.k=Chip('Altura','ruler',**DK)
    def pic(s,t):
        c=cam(mp(P6,P7,V(t,0,1.7)),.05*(1-V(t,0,1.6))+.05*V(t,1.6,4.5,IO));x=11.5*(1-V(t,.9,2.1,IO));m=s.x<x;p=s.p[m];cc=s.c[m]
        if 0<x<11.4:n=s.x[m]>x-.12;cc[n]=FE
        if x<.4:g=len(s.cp);p=np.r_[p,s.cp];cc=np.r_[cc,np.tile(FE,(g,1))]
        i,_=R(c,p,cc,ps=.034);i=np.ascontiguousarray(i);h=9.4*V(t,2.3,3.1,IO)
        if t>2.3:
            q=c.proj([(.1,14,0),(.1,14,h),(.1,13.4,0),(.1,14.6,0),(.1,13.4,h),(.1,14.6,h)])[:,:2]
            for a_,b_ in((0,1),(2,3),(4,5)):seg(i,q[a_],q[b_],TT,7,1,1-S(t,4.1,4.4))
        s.q=c.proj([(.1,14,4.7)])[0][:2];return i
    def ov(s,i,t):s.k.draw(i,t,2.9,s.o,s.q,700,1290,CR)
class S8(Scene):
    dur=3.6;tag='#CLASSIFICAÇÃO';ti='Classificar os pontos.'
    def setup(s):
        m=(np.abs(P[:,0])<46)&(P[:,1]<60);s.p=P[m];s.c=C[m].astype(np.float32);k=K[m];s.k=k;s.b=B[m]
        l=LU[m];pal=np.array([AR,FE,TF,FE,FE],np.float32);s.f=pal[k]*(.5+.75*l)[:,None];s.g=(k==0);s.v=(k==2);s.L=[Chip('Edifício','buildings',**DK),Chip('Vegetação','plant',**DK),Chip('Solo','map-trifold',**DK)];s.bl=~s.g&~s.v
    def pic(s,t):
        c=cam(mp(P7,P8,V(t,0,1.4)),.05*(1-V(t,0,1.4))+.04*V(t,1.2,3.6,IO));x=11.5*V(t,0,.8);m=~s.b|(s.p[:,0]<x) if x<11.4 else np.ones(len(s.p),bool);g,v,b=S(t,.7,1.2),S(t,1.05,1.5),S(t,1.35,1.9)
        if g<=.01:m&=s.b
        cc=np.where(s.b[:,None],s.c,CR);w_=np.where(s.g,g,np.where(s.v,v,b)).astype(np.float32)[:,None];cc=cc*(1-w_)+s.f*w_
        if v<.02:m&=~s.v
        i,_=R(c,s.p[m],cc[m],ps=.045);s.q=c.proj([(-9.2,2.5,9.5),(-13,-14,6),(6,-16,-.5)])[:,:2];return i
    def ov(s,i,t):s.L[2].draw(i,t,1.2,s.o,None,700,1470,CR);s.L[1].draw(i,t,1.5,s.o,None,80,1620,CR);s.L[0].draw(i,t,1.8,s.o,s.q[0],80,560,CR)
def dmap(p):
    g=lambda x0,z0,sx,sz,a_:a_*np.exp(-((p[:,0]-x0)/sx)**2-((p[:,2]-z0)/sz)**2);return (g(1.9,9.0,2.1,2.1,20)+g(-6.9,8.4,2.2,2.6,-18)+g(5.5,2,2.6,2,5)+np.random.default_rng(5).normal(0,1.4,len(p))).astype(np.float32)
STP=np.array([TF,TQ,(240,236,214),DA,FE],np.float32)
def ramp(d):t=np.clip((d+20)/40,0,1)*4;j=np.minimum(t.astype(int),3);return STP[j]*(1-(t-j))[:,None]+STP[j+1]*(t-j)[:,None]
class S9(Scene):
    dur=4.4;tag='#COMPARAÇÃO';ti='Ver o que mudou entre duas datas.'
    def setup(s):
        o=globals()['mk8']();s.p,s.f,s.gv=o;s.l=LU[s.m8] if 0 else None;s.d=dmap(s.p);s.fr=(~s.gv)&(s.p[:,1]<.45);s.L=[tm(x,'JetBrainsMono-Regular',30) for x in('recuou','igual','avançou')];s.k=tm('Distância M3C2','Outfit-Light',34);x=np.linspace(-20,20,560).astype(np.float32);s.rp=np.repeat(ramp(x)[None],36,0).astype(np.uint8)
    def pic(s,t):
        c=cam(mp(P8,P9,V(t,0,1.5)),.04*(1-V(t,0,1.4))+.05*V(t,1.3,4.4,IO));go=1-S(t,0,.6);m=np.ones(len(s.p),bool) if go>.02 else ~s.gv;p=s.p[m];g=S(t,.35,1.);am=float(spr(t-1.5,.6,6));gv=s.gv[m];lu=(.5+.6*mk8.l[m])[:,None];base=np.tile(np.array((196,186,160.),np.float32),(len(p),1));f=s.fr[m];base[f]=ramp(s.d[m][f]*am*1.0+(0 if am else 0));w_=np.where(gv,0,g)[:,None].astype(np.float32);cc=s.f[m]*(1-w_)+base*lu*w_
        if go<1:cc=np.where(gv[:,None],cc*go+CR*(1-go),cc)
        return R(c,p,cc,ps=.034,edl=11)[0]
    def ov(s,i,t):
        al=1-S(t,s.o,s.o+.25);n=int(560*V(t,1.4,2.2))
        if n>2 and al>0:
            r=i[470:506,80:80+n];r[:]=(r*(1-al)+s.rp[:,:n]*al).astype(np.uint8);v=S(t,1.9,2.2)*al
            for (m,wd),x in zip(s.L,(80,360,640)):blit(i,m,x-24-(0 if x==80 else wd/2 if x==360 else wd),512-24,TT,v)
            blit(i,s.k[0],80-24,552-24,TT,v)
def mk8():
    m=(np.abs(P[:,0])<46)&(P[:,1]<60);k=K[m];mk8.l=LU[m];pal=np.array([AR,FE,TF,FE,FE],np.float32);return P[m],pal[k]*(.5+.75*LU[m])[:,None],(k==0)|(k==2)|~(B[m]&(P[m][:,1]<36)&(np.abs(P[m][:,0])<14))
class S10(Scene):
    dur=3.6;tag='#ORTOFOTO';ti='Exportar a ortofoto.'
    def setup(s):
        m=B&(P[:,1]<36)&(K!=2);s.p=P[m];s.c=C[m].astype(np.float32);d=dmap(s.p);f=s.p[:,1]<.45;b=np.tile(np.array((196,186,160.),np.float32),(len(d),1));b[f]=ramp(d[f]);s.g=b*(.5+.6*LU[m])[:,None];s.L=[tm(x,'JetBrainsMono-Bold',34) for x in('largura','altura')]
    def pic(s,t):
        c=cam(mp(P9,P10,V(t,0,1.7)),.05*(1-V(t,0,1.5)));i,_=R(c,s.p,cm(s.g,s.c,1-0 if t>.7 else S(t,0,.7)),ps=.034,edl=9+40*V(t,.6,1.7));i=np.ascontiguousarray(i);s.q=c.proj([(-9.45,-.3,0),(9.45,-.3,0),(9.45,-.3,21.)])[:,:2];return i
    def ov(s,i,t):
        al=1-S(t,s.o,s.o+.25);a_,b_,d_=s.q;y=a_[1]
        if t>1.5 and al>0:
            seg(i,(0,y+2),(1080,y+2),TT,4,V(t,1.5,2.1),al);u=V(t,1.8,2.4);v=V(t,2.0,2.6)
            seg(i,(a_[0],y+70),(b_[0],y+70),TT,4,u,al);seg(i,(a_[0],y+54),(a_[0],y+86),TT,4,1,al*cl(u*4));seg(i,(b_[0],y+54),(b_[0],y+86),TT,4,1,al*S(u,.9,1))
            X=b_[0]+62;seg(i,(X,y),(X,d_[1]),TT,4,v,al);seg(i,(X-16,y),(X+16,y),TT,4,1,al*cl(v*4));seg(i,(X-16,d_[1]),(X+16,d_[1]),TT,4,1,al*S(v,.9,1))
            m,wd=s.L[0];blit(i,m,(a_[0]+b_[0])/2-wd/2-24,y+92-24,TT,al*S(t,2.3,2.6));m=np.rot90(s.L[1][0]);h,l=m.shape;blit(i,m,X+30-l/2+8,(y+d_[1])/2-h/2,TT,al*S(t,2.5,2.8))
def sunlit(p,c,az=-134.,el=41.,amb=.5):
    r=95.;e=np.array((np.cos(np.radians(az))*np.cos(np.radians(el)),np.sin(np.radians(az))*np.cos(np.radians(el)),np.sin(np.radians(el))))*r+(0,10,5);N=2600;s=Cam(e,(0,10,5),W=N,H=N,ortho=26);_,Z=render(s,p,u8(c),(0,0,0),ps=.075,ss=1,edl=0,minr=1.1);out=np.empty((len(p),3),np.float32)
    for a_ in range(0,len(p),3000000):
        g=slice(a_,a_+3000000);q=((p[g]-s.T)@s.R.T);f=-s.f;x=(s.c[0]+f*q[:,0]).astype(np.int32).clip(3,N-4);y=(s.c[1]+f*q[:,1]).astype(np.int32).clip(3,N-4);v=0
        for dx,dy in((0,0),(2,1),(-2,2),(1,-2)):v=v+(Z[y+dy,x+dx]>q[:,2]-.24)
        l=(v/4.)[:,None].astype(np.float32);out[g]=c[g]*(np.float32((.56,.58,.66))*(1-l)+np.float32((1.1,1.06,.97))*l)
    return out
def ym():return B|((np.abs(P[:,0])<30)&(P[:,1]<34)&(P[:,1]>-22)&~((P[:,0]>11.5)&(P[:,0]<15.5)&(P[:,1]<-14.5)&(P[:,1]>-18.5)&(P[:,2]>.06)))
class S11(Scene):
    dur=6.;tag='#RENDER';ti='Renderizar a nuvem.'
    def setup(s):
        m=ym();s.p=P[m];s.c=C[m].astype(np.float32);s.b=B[m];c=s.cs=cam(P11);p,cc,b_=s.p,s.c,s.b;s.day=R(c,p,sunlit(p,cc),'cr',ps=.034,edl=6)[0]
        q=c.proj(p[b_]);x,y=q[:,0].astype(int),q[:,1].astype(int);o=(x>=0)&(x<1080)&(y>=0)&(y<1920);h=np.bincount(y[o]*1080+x[o],minlength=1080*1920).reshape(1920,1080).astype(np.float32);h=cv2.GaussianBlur(h,(0,0),.9);k=(1-np.exp(-h/17.))**.8;s.x=(TT+(DA-TT)*k[:,:,None]).astype(np.uint8)
        _,Z=render(c,p[b_],u8(cc[b_]),(0,0,0),ps=.034,ss=2,edl=0);fl,_=render(c,p[b_],u8(cc[b_]),(255,255,255),ps=.034,edl=0);z=np.where(Z>1e8,90,Z).astype(np.float32);z=cv2.medianBlur(z,5);e=np.clip((np.abs(cv2.Laplacian(z,cv2.CV_32F,ksize=3))-.25)/.8,0,1);gr=cv2.cvtColor(cv2.medianBlur(fl,5),cv2.COLOR_RGB2GRAY).astype(np.float32);g=np.clip(np.hypot(cv2.Sobel(gr,5,1,0),cv2.Sobel(gr,5,0,1))/330-.25,0,1);ink=np.clip(e+g*.9,0,1)[:,:,None];s.l=(255*(1-ink)+TT*ink).astype(np.uint8);s.k=[Chip('Luz do dia','lightbulb',30,**DK),Chip('Raio X','scan',30),Chip('Ilustração','stack',30,**DK)]
    def pic(s,t):
        if t<2.3:
            g=S(t,.3,1.);c=cam(mp(P10,P11,V(t,0,1.4)));sl=sunlit(s.p,s.c,-80-54*V(t,.5,2.25,IO),20+21*V(t,.5,2.25,IO));m=s.b if g<.02 else slice(None);k=S(t,.0,.5);cc=s.c[m]*(1-k)+sl[m]*k
            if g<1 and g>=.02:cc=np.where(s.b[:,None],cc,cc*g+CR*(1-g))
            return R(c,s.p[m],cc,ps=.034,edl=6)[0]
        z=1+.03*V(t,2.3,4.6,IO)*(1-V(t,4.6,5.95,IO));d,x,l=(zoom(q,z) for q in(s.day,s.x,s.l));T=620;e1=V(t,2.3,3.,IO);e2=V(t,3.4,4.1,IO);e3=V(t,4.6,5.2,IO);e4=V(t,5.55,5.98,IO)
        # x1: limite dia|raioX ; x2: limite raioX|ilustracao
        if e2<=0:x1,x2=int(1080*(1-e1)),1080
        else:x2=1080*(1-e2);x1=0;x1=x1+(360-x1)*e3;x2=x2+(720-x2)*e3;x1+=(1080-x1)*e4;x2+=(1080-x2)*e4;x1,x2=int(x1),int(x2)
        o=d.copy();o[T:,x1:x2]=x[T:,x1:x2];o[T:,x2:]=l[T:,x2:]
        for q in(x1,x2):
            if 2<q<1078:o[T:,q-2:q+2]=255
        s.X=(x1,x2);return o
    def ov(s,i,t):
        if t>.8:s.k[0].draw(i,t,.9,2.2,None,80,540-90,CR)
        s.k[1].draw(i,t,2.7,3.5,None,80,650,TT);s.k[2].draw(i,t,3.8,4.6,None,80,650,WH)
        if t>4.9:
            for n,(k,b_) in enumerate(zip(s.k,(CR,TT,WH))):k.draw(i,t,5.0+.05*n,5.5,None,24+360*n,650,b_)
class S12(Scene):
    dur=5.6;tag='#RENDER';ti='Criar o voo de câmera.';out=2.55;wipe='tt'
    def setup(s):
        m=(np.abs(P[:,0])<33)&(P[:,1]<44)&(P[:,1]>-34);s.p=P[m];s.c=sunlit(s.p,C[m].astype(np.float32));s.in11=ym()[m];t=np.linspace(0,1,241);a_=np.radians(200+190*t);r=27-6*t;s.pt=np.c_[r*np.cos(a_),10+r*1.05*np.sin(a_),4+17*t**1.3]
    def pic(s,t):
        fv=V(t,2.6,3.5,IO);g=S(t,.1,.9);k=V(t,3.1,5.6,bez(.45,0,.3,1));u=k*122;j=int(min(u,239));e=s.pt[j]+(s.pt[j+1]-s.pt[j])*(u-j);c=cam(mp(P11,P12,V(t,0,1.4)),.05*V(t,1,3,IO))
        if fv>0:
            E=mix(c.T,e,fv);d1=mix(P12.t,(0,12,8.),fv);c=Cam(E,d1,mix([36],[66],fv)[0],W=1080,H=1920,shift=(0,150*(1-fv)))
        cc=s.c if g>=1 else np.where(s.in11[:,None],s.c,s.c*g+CR*(1-g));m=slice(None) if g>.02 else s.in11;i,Z=R(c,s.p[m],cc[m],ps=.04,edl=5);i=np.ascontiguousarray(i);al=1-S(t,2.8,3.3);s.al=al
        if t>.9 and al>0:
            n=int(240*V(t,.9,2.2,IO));q=c.proj(s.pt[:n+1]);xy=q[:,:2];z=Z[np.clip(xy[:,1].astype(int),0,1919),np.clip(xy[:,0].astype(int),0,1079)];o=i.copy();h=i.copy()
            for y in range(n):cv2.line(o if z[y]>q[y,2]-.2 else h,tuple(int(v*16) for v in xy[y]),tuple(int(v*16) for v in xy[y+1]),tuple(map(float,FE)),9,cv2.LINE_AA,4)
            i=cv2.addWeighted(h,.35*al,i,1-.35*al,0);dm=(cv2.absdiff(o,s0:=o) if 0 else None);mk=np.all(np.abs(o.astype(np.int16)-FE)<60,2)[:,:,None]*al;i=(i*(1-mk)+FE*mk).astype(np.uint8)
            for w_,b_ in enumerate((0,80,160,240)):
                if n>=b_:
                    v=t-(.9+1.3*(.0,.42,.58,.95)[w_]);sc=float(spr(v,.6,12)) if v>0 else 0;e_=s.pt[b_];d=np.array((0,12,7.))-e_;d/=np.linalg.norm(d);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);U_=np.cross(r,d);qq=c.proj([e_]+[e_+4.5*sc*(d+x*.5*r+y*.32*U_) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))])[:,:2]
                    for y in range(4):seg(i,qq[0],qq[1+y],FE,4,1,al);seg(i,qq[1+y],qq[1+(y+1)%4],FE,4,1,al)
                    dot(i,qq[0],15*sc,FE,al)
        return i
GG=[('Abrir','LAS, LAZ, E57, PLY'),('Registrar','pares, ICP, escala, georreferência'),('Limpar','laço, ruído, sobreposição, objetos soltos'),('Classificar','solo, vegetação, altura sobre o solo'),('Medir','distâncias, seções, planicidade, verticalidade'),('Analisar','M3C2, planos, rugosidade, curvas de nível'),('Exportar','LAS, LAZ, ortofoto, relatório, imagem, vídeo')]
class S13(Scene):
    dur=5.;tag='#FUNÇÕES';ti='O que já funciona.';bg='tt'
    def setup(s):s.R=[(tm(a_,'Outfit-ExtraBold',54)[0],tm(b_,'Outfit-Light',38)[0]) for a_,b_ in GG]
    def pic(s,t):return PAD['tt'].copy()
    def ov(s,i,t):
        for k,(m,n) in enumerate(s.R):
            u=t-.9-.17*k;y=410+168*k
            if u<=0:continue
            v=IN(cl((t-s.o-.02*k)/.28));e=oe(u/.7);al=cl(u*4)*(1-v);x=80+0;cv2.rectangle(i,(80,y),(80+int(920*e*(1-v)),y+2),(78,127,119),-1);dy=30*(1-e)-20*v;blit(i,m,56,y+18-24+dy,DA,al);blit(i,n,56,y+88-24+dy*1.4,CR,cl((u-.08)*4)*(1-v))
class S14(Scene):
    dur=5.;tag='#EMUSO';ti='O Nebula em uso.';bg='tt';wipe='tf';out=4.35
    def setup(s):s.m=rr(920,1090,12,1);s.o_=rr(920,1090,12,0,3);s.k=Chip('Gravação de tela entra aqui','monitor')
    def pic(s,t):return PAD['tt'].copy()
    def ov(s,i,t):
        u=t-.5
        if u>0:e=float(spr(u,.8,8));al=cl(u*4);blit(i,s.m,80,420+90*(1-e),TF,al);blit(i,s.o_,80,420+90*(1-e),CR,al*.8);s.k.draw(i,t,1.1,99,None,540-s.k.w/2,930,TF)
class S15(Scene):
    dur=4.6;tag='#CÓDIGOABERTO';ti='Livre, aberto | e em evolução.';bg='tf';out=3.5
    def setup(s):
        m=B&(P[:,1]<36);s.p=P[m];s.c=C[m];s.h=22./6;s.s=np.clip(((s.p[:,2]+.7)/s.h).astype(int),0,5);s.dz=np.array((0,.55,1.1,1.65,2.2,2.9));s.L=[tm(f'0.{k+1}','JetBrainsMono-Bold',44)[0] for k in range(6)];s.t=np.arange(6)*.24+.35
    def cam(s,t):return cam(P15,.05*V(t,0,4.6,IO)-.05)
    def pic(s,t):
        q=1-V(t,3.1,3.95,IO);f=np.array([float(spr(t-x,.74,8)) if t>x else 0 for x in s.t]);dz=(s.dz*q+30*(1-f)).astype(np.float32);on=np.array([t>x for x in s.t]);m=on[s.s];c=s.cam(t);s.y=[c.proj([(10.6,-.8,-.7+(k+.5)*s.h+dz[k])])[0][:2] for k in range(6)]
        if not m.any():return PAD['tf'].copy()
        p=s.p[m].copy();p[:,2]+=dz[s.s[m]];i,s.Z=R(c,p,s.c[m],'tf',ps=.034);s.cc=c;return i
    def ov(s,i,t):
        for k,m in enumerate(s.L):
            u=t-s.t[k]-.3
            if u>0:blit(i,m,s.y[k][0]+26-24,s.y[k][1]-28-24,CR if k==5 else DA,cl(u*4)*(1-S(t,3.1,3.5)))
class M2(Morph):
    def __init__(s,sc):
        t=sc.dur;i=sc.pic(t);c,Z=sc.cc,sc.Z;yy,xx=np.where(Z<1e8);r=np.random.default_rng(5);n=min(len(yy),440000);k=r.choice(len(yy),n,replace=False);yy,xx=yy[k],xx[k];z=Z[yy,xx];s.col=i[yy,xx].astype(np.float32);q=np.c_[(xx+.5-c.c[0])*z/c.f,(yy+.5-c.c[1])*z/c.f,z];s.P=(q@c.R+c.T).astype(np.float32);d=DOT;pr=d[:,2]**2*d[:,3];j=r.choice(len(d),n,p=pr/pr.sum());th=r.random(n)*6.2832;Rr=d[j,2]*np.sqrt(r.random(n));T=np.c_[d[j,0]+Rr*np.cos(th),d[j,1]+Rr*np.sin(th)]
        def order(x,y,m=90):b=np.argsort(np.argsort(x,kind='stable'))*m//len(x);return np.lexsort((y,b))
        A=order(xx+r.normal(0,55,n),yy+r.normal(0,55,n));u=(T[:,0]-T[:,1]*.35)+r.normal(0,1.2,n);O=order(u,T[:,1]+T[:,0]*.35);s.T=np.empty((n,2),np.float32);s.T[A]=T[O];s.n=n;s.dl=((yy-yy.min())/np.ptp(yy)*.62+r.random(n)*.38).astype(np.float32);s.a=r.random(n).astype(np.float32);s.jt=r.normal(0,46,(n,2)).astype(np.float32);s.wt=r.uniform(.7,1.3,n).astype(np.float32);s.c=c;s.i=i
class SM:
    def __init__(s):
        s.mo=M2(S15());s.T=Tag('#CÓDIGOABERTO');s.W=Words('Baixe, teste e conte | o que falhou.',80,900,92,t0=5.0);s.k=Chip('Link na bio','link-simple',38);s.tw=9.2;s.dur=s.tw+1.;s.b=None
    def pure(s,t):
        mt=t-.1;Tx=2.75;T1=Tx+.35;Tl=T1+.75
        if mt<2.95:
            k=S(t,.02,.3);i=cv2.addWeighted(s.mo.i,1-k,PAD['tf'],k,0) if k<1 else PAD['tf'].copy();i=s.mo.draw(np.ascontiguousarray(i),max(mt,0),s.mo.c,min(1,k*1.6))
        else:i=PAD['tf'].copy()
        x=S(mt,Tx-.35,Tx+.15);g=V(mt,Tl,Tl+.95,IO);sz=S0*(S1_/S0)**g*(1+.012*np.sin((mt-Tx)*2.2)*(1-g));ce=C0+(C1-C0)*np.array((g,V(mt,Tl+.04,Tl+.94,IO)))
        if mt>T1:tile(i,max(sz*float(spr(mt-T1,.7,10)),4),ce)
        if x>0:mark(i,sz,ce,x,WH+(TT-WH)*S(mt,T1,T1+.3))
        for n,(m,xx) in enumerate(LET):
            u=mt-Tl-.52-n*.055
            if u>0:
                e=float(spr(u,.76,10));h=m.shape[0];r=int((1-e)*200);q=np.zeros_like(m)
                if r>=0:q[r:]=m[:h-r] if r<h else 0
                else:q[:r]=m[-r:]
                blit(i,q,xx-24,518,CR)
        s.T.draw(i,mt,Tl+.75);s.W.draw(i,t);s.k.draw(i,t,7.2,99,None,80,1156,TF);return i
    def frame(s,t):
        if t<s.tw:return s.pure(t)
        if s.b is None:s.b=s.pure(s.tw)
        return wipe(s.b,(t-s.tw))
class SA:
    dur=5.6
    def __init__(s):
        global HP
        c,_=camA(1.);q=c.proj(P);v=B&(C.min(1)>150)&(q[:,2]>.5)&(np.hypot(q[:,0]-400,q[:,1]-1150)<60);HP=P[v][np.argmin(q[v][:,2])]
    def frame(s,t):return fA(t)
class SL:
    dur=3*TC+.4
    def frame(s,t):return fL(t)
CL={'01':SA,'02':S2,'03':S3,'04':S4,'05':S5,'06':S6,'07':S7,'08':S8,'09':S9,'10':S10,'11':S11,'12':S12,'13':S13,'14':S14,'15':S15,'16':SM,'17':SL}
if __name__=='__main__':
    if w not in('13','14','17'):init()
    sc=CL[w]()
    if ST:
        for f in ST:Image.fromarray(sc.frame(f*sc.dur)).save(f't2/v/{w}_{int(f*1000):04d}.jpg',quality=86)
    else:
        p=enc('V'+w)
        for n in range(round(sc.dur*30)):p.stdin.write(np.ascontiguousarray(sc.frame(n/30)).tobytes())
        fin(p,'V'+w);print(w,'ok',sc.dur)
