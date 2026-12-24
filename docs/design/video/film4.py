# roteiro novo (24 quadros), nos tempos estimados da narracao. uso: film4.py N [fracoes]  | N = 1..16
import sys
_b=sys.argv[1:];src=open('film3.py').read().split("\nif __name__=='__main__':")[0]
for a_,b_ in (("6.25/6","5.4/6"),("&(D<74)","&(D<74*s.fe+1e-6)"),("g=62*V(t,.35,1.3)","g=62*V(t,.35,1.3)*s.fe"),
  ("g,v,b=S(t,.7,1.2),S(t,1.05,1.5),S(t,1.35,1.9)","b,g,v=S(t,.75,1.2),S(t,1.2,1.7),S(t,1.65,2.1)"),("Chip('Edifício'","Chip('Construção'"),
  ("s.L[2].draw(i,t,1.2,","s.L[2].draw(i,t,1.4,"),("s.L[1].draw(i,t,1.5,","s.L[1].draw(i,t,1.85,"),("s.L[0].draw(i,t,1.8,","s.L[0].draw(i,t,1.0,")):
    assert a_ in src,a_;src=src.replace(a_,b_)
sys.argv=['x',_b[0]]+_b[1:];exec(src)
from scipy.interpolate import PchipInterpolator
class Wrap:   # cena existente em outro ritmo: pts = [(tempo novo, tempo da cena)]
    def __init__(s,c,dur,pts,ti,t0,z=92,wipe=None,out=None,tag=None):
        s.dur=dur;s.f=PchipInterpolator(*zip(*pts));s.wipe=wipe;c.wipe=None;c.ti='';s.c=c();s.fg=s.c.fg;s.o=dur-.42 if out is None else out;s.c.o=float(s.f(s.o));s.c.fe=1.
        s.T=Tag(tag or c.tag,col=TF if c.bg=='cr' else DA);s.W=Words(ti,80,240,z,t0=t0,col=s.fg) if ti else None
    def pre(s,t):pass
    def frame(s,t):
        s.pre(t);u=float(s.f(t));i=np.ascontiguousarray(s.c.pic(u)).copy();s.T.draw(i,t,.05,s.o)
        if s.W:s.W.draw(i,t,s.o)
        s.c.ov(i,u)
        if s.wipe and t>s.dur-CUT:i=dots(i,(t-s.dur+CUT)/(CUT-1/30),PAD[s.wipe])
        return i
def linear(d,v):return [(0,0),(d/2,v/2),(d,v)]
CM=(-1.6,-6.2,5.9),(.9,0,8.3)
class N1:   # quadros 1 e 2: os pontos formam a igreja; mergulho na parede e recuo
    dur=15.
    def __init__(s):
        r=np.random.default_rng(9);m=(np.abs(P[:,0])<60)&(P[:,1]<70);s.p,s.c,s.b,s.u,s.k=P[m],C[m],B[m],U[m],a.b[m];p=s.p
        z=np.clip(p[:,2]/21,0,1);s.dl=(.55*z+.22*np.clip(np.hypot(p[:,0],p[:,1]-6)/50,0,1)+.23*r.random(len(p),dtype=np.float32)).astype(np.float32)
        x,y,h=p.T;s.of=np.c_[np.sin(y*.19+h*.31+1.3)*8+(s.u-.5)*9,np.cos(x*.17-h*.27)*8,np.sin(x*.23+y*.13)*4+7+r.random(len(p),dtype=np.float32)*6].astype(np.float32)
        s.T=Tag('#NUVEMDEPONTOS');s.W1=Words('Documentar construções existentes.',80,240,92,t0=4.5);s.W2=Words('Cada ponto | é uma medida.',80,240,124,t0=9.9);s.k1=Chip('Imagem ilustrativa','cube',30);s.k2=Chip('Posição e cor','target')
        c=s.cam(0.,0);q=c.proj(p);v=s.b&(s.c.min(1)>150)&(q[:,2]>.5)&(np.hypot(q[:,0]-400,q[:,1]-1150)<60);s.hp=p[v][np.argmin(q[v][:,2])]
    def cam(s,e,daz):
        eye=np.array(mix(CM[0],(-25,-43,9),e**1.5));t_=np.array(mix(CM[1],(0,4,9.6),e**.8));d=eye-t_;d=np.array((d[0]*np.cos(daz)-d[1]*np.sin(daz),d[0]*np.sin(daz)+d[1]*np.cos(daz),d[2]));return Cam(t_+d,t_,46-15*e,W=1080,H=1920,shift=(0,60+150*e))
    def frame(s,t):
        e=1-V(t,8.9,11.3,bez(.55,0,.25,1))+V(t,12.5,15,IO);c=s.cam(e,.10*(1-V(t,0,9,IO)))
        if t<6.7:
            m=s.u<.30+.70*S(t,3.2,6.2);w_=FLOW(np.clip((t-.05-3.4*s.dl[m])/2.6,0,1)).astype(np.float32);on=np.ones(len(w_),bool);p=s.p[m][on];w_=w_[on];o=s.of[m][on]*(1-w_)[:,None];g=.9*(1-w_);x,y=p[:,0],p[:,1]-6;q=np.c_[x*np.cos(g)-y*np.sin(g),x*np.sin(g)+y*np.cos(g)+6,p[:,2]].astype(np.float32)+o;cc=s.c[m][on]*(w_*.3+.7)[:,None]+TT*(.3-.3*w_)[:,None];ps=.030
        else:
            f=1. if t<8.9 else (S(e,.45,.92) if t<12 else 0.);l=np.sqrt(((s.p-c.T.astype(np.float32))**2).sum(1));m=s.u<np.maximum(np.clip((l/9.)**2*(.30+1.2*e),.05,1),S(e,.55,.95))
            if e<.8:m&=s.p[:,1]<np.where(s.b,.45+40*S(e,.3,.8),99)
            if f<.02:m&=s.k
            q=s.p[m];cc=s.c[m]
            if .02<=f<1:h=~s.b[m];cc=cc.astype(np.float32);cc[h]=cc[h]*f+TT*(1-f)
            ps=.012+.018*e
        i=np.ascontiguousarray(R(c,q,cc,'tt',ps=ps,edl=9*S(e,.1,.6),minr=.55,maxr=2.2 if t<6.7 else 40)[0]).copy();scrim(i,TT,.84*(1-S(t,14.2,14.9)));s.T.draw(i,t,.1,14.4);s.W1.draw(i,t,8.55);s.W2.draw(i,t,14.4);s.k1.draw(i,t,5.6,8.5,None,80,1650,TT)
        if t>11:h=c.proj(s.hp)[0][:2];s.k2.draw(i,t,11.2,12.7,h,min(max(h[0]+90,80),1000-s.k2.w),h[1]+130)
        return i
class N3(S3):   # quadros 4 e 5: reduzir custa detalhe -> a ideia oposta (caixa volta, nada fica de fora)
    dur=12.;ti='Reduzir antes de olhar custa detalhe.';t0=.6;out=6.65
    def setup(s):
        S3.setup(s);s.T2=Tag('#COMOFUNCIONA');s.W2=Words('A nuvem pode ser | maior que a memória.',80,240,92,t0=8.5);s.k=Chip('Memória do computador','cpu')
    def pic(s,t):
        if t<7.1:q=mp(P2,s.P3,V(t,0,1.9,IO));daz=.05*(1-V(t,0,1.9,IO))+.05*V(t,1.6,7.1,IO)
        else:q=mp(s.P3,P2,V(t,7.1,8.9,IO));daz=.05*(1-V(t,7.1,8.9,IO));k4=V(t,10.3,12.,bez(.5,0,.3,1));q=mp(q,s.P4,k4) if k4>0 else q
        c=cam(q,daz);y=s.two;kb=S(t,7.2,8.7);B0=bgmix(kb);bc=TT+(TF-TT)*kb;g=S(t,.15,1.2)*(1-S(t,7.1,8.1))
        if t<.7:k=sm(26./2.5-y.d/2.5)*(y.d>.02)*(1-S(t,0,.7));cc=y.c*(1-k[:,None])+y.D*k[:,None]
        else:cc=y.c
        X=-8+548*(V(t,1.9,3.9,IO)-V(t,7.1,8.2,IO));x=int(round(X));gc=s.gc*g+bc*(1-g);u2=g>.02
        i,Z=render(c,np.r_[y.p,s.gp] if u2 else y.p,u8(np.r_[cc,gc] if u2 else cc),B0,ps=.030+.004*S(t,0,1.),ss=2,edl=9,minr=.55);i=np.ascontiguousarray(i).copy();m=(y.lo+y.hi)/2
        if t<.45:h=(y.hi-y.lo)*(1+.18*S(t,0,.45));i=edges(i,c,[m-h/2],h,1-S(t,.02,.42),Z,5,.4,WH)
        al=S(t,8.9,9.15)*(1-S(t,10.6,11.1))
        if al>0:h=(y.hi-y.lo)*(1.25-.25*float(spr(t-8.9,.75,9)));i=edges(i,c,[m-h/2],h,al,Z,5,.4,WH)
        if x>0:
            m_=s.u<.0052;n=s.gu<.0095;r_=render(c,np.r_[y.p[m_],s.gp[n]] if u2 else y.p[m_],u8(np.r_[y.c[m_],gc[n]] if u2 else y.c[m_]),B0,ps=.085,ss=2,edl=0)[0];i[:,:x]=r_[:,:x]
        if x>-6:
            h=int(1360*V(t,1.5,2.3)*(1-V(t,7.6,8.2,IN)))
            if h>0:cv2.rectangle(i,(max(x-2,0),1920-h),(x+2,1920),(255,255,255),-1)
        return i
    def ov(s,i,t):s.a.draw(i,t,3.6,6.65,None,80,1420,TT);s.b.draw(i,t,3.8,6.65,None,590,1420,TT);s.T2.draw(i,t,7.5,11.5);s.W2.draw(i,t,11.5);s.k.draw(i,t,9.2,10.5,None,80,1560,TF)
class N8(Scene):   # quadro 8: Rust, todos os blocos processados ao mesmo tempo
    dur=6.;tag='#COMOFUNCIONA';ti='Escrito em Rust, usa todos os núcleos.';t0=.45;bg='tf';wipe='cr';out=5.4
    def setup(s):
        blocks();s.p=P[a.b];s.c=C[a.b].astype(np.float32);l=LU[a.b];s.d0=(TF*.9+CR*(.1*l)[:,None]).astype(np.float32);s.d1=(TF*.8+CR*(.22*l)[:,None]).astype(np.float32);s.zl=((s.p[:,2]-M2[I2][:,2])/9).astype(np.float32);r=np.random.default_rng(2);s.fe_=r.uniform(3.2,4.5,len(M2));s.o1=(E1*.07).astype(np.float32);s.o2=(E2*.10).astype(np.float32)
        g=~a.b&(np.abs(P[:,0])<44)&(U<.42);s.gp=P[g];s.gd=(TF*.9+CR*(.1*LU[g])[:,None]).astype(np.float32);s.P5=Pose((-66,-52,62),(-3,-3,1),40,(20,120));s.P8=Pose((-60,-60,42),(0,16,9.5),25,(0,210));s.lb=tm('Núcleos do processador','Outfit-Light',36);s.ph=r.random(8)*6.28
    def pic(s,t):
        k=V(t,0,1.8,IO);c=cam(mp(s.P5,s.P8,k),.05+.14*k+.05*V(t,1.5,6,IO));ab=float(spr(t-.9,.8,7))*(1-V(t,4.75,5.35,IO)) if t>.9 else 0.;fr=CAM(np.clip((t-1.35)/(s.fe_-1.35),0,1))*1.03;f=fr[I2].astype(np.float32);dn=s.zl<f;b0=S(t,.2,1.2);cc=np.where(dn[:,None],s.c,s.d0*(1-b0)+s.d1*b0)
        if 1.35<t<4.6:cc[(np.abs(s.zl-f)<.022)&(f<1)]=DA
        p=s.p+((s.o1*ab)[I1]+(s.o2*ab)[I2]);g=1-S(t,0,1.)
        if g>.02:p=np.r_[p,s.gp];cc=np.r_[cc,s.gd*g+TF*(1-g)]
        return R(c,p,cc,'tf',ps=.05-.016*k,edl=5+4*k,minr=1-.45*k)[0]
    def ov(s,i,t):
        al=1-S(t,s.o,s.o+.25)
        for n in range(8):
            v=t-1.3-.03*n
            if v>0:q=44*float(spr(v,.62,12));z=max(int(q),1);on=.70+.30*np.sin(t*7+s.ph[n])**2 if t<4.5 else 1.;blit(i,np.ones((z,z),np.float32),80+56*n+22-q/2,490+22-q/2,DA,al*cl(v*6)*on)
        blit(i,s.lb[0],80-24,552-24,CR,al*S(t,1.6,1.95))
class N9(Scene):   # quadro 9: laser, drone e SLAM entram quando citados
    dur=11.;tag='#REGISTRO';ti='Juntar levantamentos diferentes.';t0=3.7
    def setup(s):
        M=B&(P[:,1]<36);p,c,l,u=P[M],C[M].astype(np.float32),LU[M],U[M];t=((K[M]==4)&(p[:,2]>4.4))|(p[:,2]>10.15);sl=~t&(p[:,1]>13.5);q=~t&~sl;s.g={n:(p[m],c[m],f,u[m]) for n,m,f in(('q',q,flat(BEI,l[q])),('t',t,flat(TF,l[t],.55,.85)),('s',sl,flat(AR,l[sl],.45,.6)))}
        h=p[sl];s.as_=h[np.argmin(np.abs(h-(-8.5,17,4.)).sum(1))];s.PR=Pose((-36,-46,24),(-1,9,9.5),38,(40,190));h=p[q&(p[:,1]>12.9)];s.ps=[h[np.argmin(h[:,0]+3*np.abs(h[:,2]-z))] for z in(2.5,8.5)];s.pt=[(-9.0,.2,10.15),(1.75,-.05,10.15)]+[tuple(p[t][np.argmin(np.abs(p[t]-(-6.5,12,11.)).sum(1))])];s.k=[Chip('Laser terrestre','scan',**DK),Chip('Drone','camera',**DK),Chip('SLAM','map-trifold',**DK)]
    def mv(s,n,q,t):
        k=1-V(t,8.4,9.8,FLOW);v=max(t-9.65,0);j=1.0*np.exp(-5.5*v)*np.sin(26*v)
        if n=='q':return np.asarray(q,np.float32)
        if n=='t':a_=-9*k+j;d=np.array((1.5*k+j*.12,0,7.2*k+6*(1-float(oe((t-5.6)/1.3)))));d[2]*=1
        else:a_=7*k-j;h=1-float(oe((t-6.3)/1.2));d=np.array((-5.5*k-5*h,6.5*k+4*h-j*.1,-.5*k))
        a_=np.radians(a_);r=np.array([[np.cos(a_),-np.sin(a_),0],[np.sin(a_),np.cos(a_),0],[0,0,1]]);return ((np.asarray(q,float)-(0,14,0))@r.T+(0,14,0)+d).astype(np.float32)
    def pic(s,t):
        c=cam(mp(s.PR,P6,V(t,7.9,9.9,IO)),.10*V(t,0,11,IO)-.05);p,cc=[],[];g=S(t,9.95,10.85)
        for n,(q,col,f,u) in s.g.items():
            if t<4.95:
                w_=S(t,3.9,4.8);m=slice(None) if n=='q' or w_<=0 else u>w_*1.01;p.append(q[m]);cc.append(cm(col[m],f[m],w_) if w_>0 else col[m]);continue
            t0_={'q':0,'t':5.6,'s':6.3}[n]
            if t<=t0_:continue
            m=u<S(t,t0_,t0_+.7)*1.01 if n!='q' and t<t0_+.75 else slice(None);p.append(s.mv(n,q[m],t));cc.append(cm(f[m],col[m],g) if g>0 else f[m])
        i,Z=R(c,np.concatenate(p),np.concatenate(cc),ps=.034,edl=9);i=np.ascontiguousarray(i).copy();al=1-S(t,9.6,9.9)
        for n,(k_,q) in enumerate([('t',x) for x in s.pt]+[('s',x) for x in s.ps]):
            u=t-7.4-.15*n
            if u>0 and al>0:x,y=c.proj([q,s.mv(k_,[q],t)[0]])[:,:2];rr_=14*float(spr(u,.55,14));seg(i,x,y,FE,6,oe((u-.1)/.4),al);dot(i,x,rr_,FE,al);dot(i,y,rr_ if u>.12 else 0,FE,al)
        s.q=c.proj([(-4,-.4,3.2),s.mv('t',[(-6.86,2.5,19.5)],t)[0],s.mv('s',[s.as_],t)[0]])[:,:2];return i
    def ov(s,i,t):s.k[0].draw(i,t,5.0,8.2,s.q[0],560,1560,CR);s.k[1].draw(i,t,5.9,8.2,s.q[1],80,560,CR);s.k[2].draw(i,t,6.6,8.2,s.q[2],80,1400,CR)
class N14(S14):
    dur=7.;ti='';out=6.35
    def setup(s):s.m=rr(920,1400,12,1);s.o_=rr(920,1400,12,0,3);s.k=Chip('Gravação de tela entra aqui','monitor')
    def ov(s,i,t):
        u=t-.3
        if u>0:e=float(spr(u,.8,8));al=cl(u*4);blit(i,s.m,80,250+90*(1-e),TF,al);blit(i,s.o_,80,250+90*(1-e),CR,al*.8);s.k.draw(i,t,.9,99,None,540-s.k.w/2,915,TF)
def F5():
    q=Wrap(S5,7.,[(0,0),(1.6,1.5),(3.,2.5),(4.2,2.9),(6.4,5.),(7.,5.6)],'Só carrega o que a câmera vê.',1.0,out=6.2);q.pre=lambda t:setattr(q.c,'fe',1-V(t,6.3,6.95,IN));return q
def F4():
    globals()['bgmix']=lambda k:PAD['tf'];S4.pic=lambda s,t:scB(t)[0];return Wrap(S4,9.,[(0,.25),(2.9,.97),(3.9,1.7),(4.9,2.),(6.2,3.1),(7.1,3.5),(9.,5.4)],'Octree: cada cubo | se divide em oito.',2.9,104,out=8.38)
def F13():
    S13.ti='Isto é só uma parte.';return S13()
CL4={1:N1,2:lambda:Wrap(S2,9.,[(0,0),(1.9,.7),(3.,1.5),(7.2,3.),(9.,4.2)],'A nuvem não cabe na memória.',5.3),3:N3,4:F4,5:F5,6:N8,7:N9,
 8:lambda:Wrap(S7,4.2,linear(4.2,4.5),'Cortar e medir.',.2),9:lambda:Wrap(S8,4.,linear(4.,3.6),'Separar construção, | solo e vegetação.',.2),10:lambda:Wrap(S9,4.4,linear(4.4,4.4),'Ver o que mudou entre duas datas.',.2,out=3.78),11:lambda:Wrap(S10,4.,linear(4.,3.6),'Extrair a ortofoto.',.2),
 12:lambda:Wrap(S11,9.,[(0,0),(2.6,.95),(5.,2.29),(5.7,2.45),(6.3,3.),(6.7,3.4),(7.3,4.12),(7.8,4.6),(8.3,5.2),(8.55,5.5),(9.,6.)],'Renderizar a nuvem.',1.8),13:S12,14:F13,15:N14,16:SL}
def cena(n):   # as cenas 6 e 8 terminam no primeiro quadro da seguinte, para a emenda nao saltar
    if n not in(6,8):return CL4[n]()
    x=CL4[n+1]();q=np.ascontiguousarray(x.frame(0)).copy();del x
    if n==6:PAD['prox']=q;N8.wipe='prox';return N8()
    sc=CL4[8]();f=sc.frame;sc.frame=lambda t:cv2.addWeighted(np.ascontiguousarray(f(t)),1-S(t,3.75,4.166),q,S(t,3.75,4.166),0);return sc
if __name__=='__main__':
    n_=int(w)
    if n_ not in(14,15,16):init()
    sc=cena(n_)
    if ST:
        for f in ST:Image.fromarray(np.ascontiguousarray(sc.frame(f*sc.dur))).save(f't2/v/n{n_:02d}_{int(f*1000):04d}.jpg',quality=86)
    else:
        p=enc(f'N{n_:02d}')
        for n in range(round(sc.dur*30)):p.stdin.write(np.ascontiguousarray(sc.frame(n/30)).tobytes())
        fin(p,f'N{n_:02d}');print(n_,'ok',sc.dur)
