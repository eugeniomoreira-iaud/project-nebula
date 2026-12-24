import sys;from k import *;import anim as a;from r import render,Cam,L as LB,ptr;import ctypes
T_A,T_B=5.4,6.4;mix=a.mix;w=sys.argv[1];ST=[float(x) for x in sys.argv[2:]]   # tempos extras = stills
def camA(t):
    e=float(CAM(cl((t-.35)/4.6)));e2=e**1.5;return Cam(mix((-6.6,-2.3,6.4),(-25,-43,9),e2),mix((-3.2,-.2,8.4),(0,4,9.6),float(CAM(cl((t-.3)/3.6)))),46-15*e,W=1080,H=1920,shift=(0,60+150*e)),e
def bgmix(k):return cv2.addWeighted(PAD['tf'],k,PAD['tt'],1-k,0)
def scA(t):
    P,C,U,B=a.P,a.C,a.U,a.B;c,e=camA(t);dst=np.sqrt(((P-c.T)**2).sum(1));lim=np.clip((dst/9.)**2*(.30+1.2*e),.05+.95*sm((t-2.4)/2),1);m=U<lim;f=float(sm((t-2.5)/1.5)*(1-sm((t-4.55)/.75)))
    if t<4:m&=P[:,1]<np.where(B,.45+40*float(sm((t-2.5)/1.5)),99)
    if f<.02:m&=a.b
    cc=C[m]
    if f<1:g=~B[m];cc=cc.copy();cc[g]=(cc[g]*f+TT*(1-f)).astype(np.uint8)
    i,_=render(c,P[m],cc,PAD['tt'],ps=.012+.018*e,ss=2,edl=9*float(sm((t-2.4)/2)),minr=.55,maxr=40);return i,c
# ---- blocos
def blocks():
    global I1,I2,E1,E2,M1,M2,D1,D2,LO,V1,V2
    p=a.P[a.b];LO=np.array((-18,-1.4,-.9));mid=LO+18
    def ix(s):
        q=np.floor((p-LO)/s).astype(int);u,i,n=np.unique(q,axis=0,return_inverse=True,return_counts=True);return u,i.ravel(),n
    u1,I1,n1=ix(18.);u2,I2,n2=ix(9.);M1=LO+u1*18;M2=LO+u2*9;E1=(M1+9-mid);c2=M2+4.5;par=LO+(np.floor((c2-LO)/18)+.5)*18;E2=c2-par
    D1=np.random.default_rng(3).permutation(len(u1))*.035;d=np.abs(E2).sum(1)*0+c2[:,2]*.012+(c2[:,1])*.008;D2=d-d.min();V1=n1>400;V2=n2>400
    global PA;PA=np.array([np.where((np.floor((c-LO)/18)==u1).all(1))[0][0] for c in c2])
def edges(img,cam,los,sz,al,Z,w=3,hid=.24,ec=DA):
    fr=img.copy();bk=img.copy();col=tuple(map(float,ec))
    for lo in los:
        c=np.array([[x,y,z] for x in(0,1) for y in(0,1) for z in(0,1)],float)*sz+lo
        for i in range(8):
            for b in(1,2,4):
                j=i|b
                if j==i:continue
                n=48;q=cam.proj(c[i]+(c[j]-c[i])*np.linspace(0,1,n+1)[:,None]);xy=q[:,:2];g=np.clip(xy.astype(int),0,[1079,1919]);v=Z[g[:,1],g[:,0]]>q[:,2]-.15
                for k in range(n):cv2.line(fr if v[k] else bk,tuple(int(z*16) for z in xy[k]),tuple(int(z*16) for z in xy[k+1]),col,w,cv2.LINE_AA,4)
    if al<1:cv2.addWeighted(fr,al,img,1-al,0,fr)
    # bk: arestas ocultas, mais fracas
    d=cv2.absdiff(bk,img).max(2)>0;o=cv2.addWeighted(bk,hid*al,img,1-hid*al,0);d2=(cv2.absdiff(fr,img).max(2)==0)&d;fr[d2]=o[d2];return fr
def scB(t,col=None):  # col = tempo desde o recolhimento (cena M)
    w=float(CAM(cl(t/2.1)));eye=mix((-25,-43,9),(-60,-60,42),w);an=np.radians(11*(t/6)*float(sm(t/1.5)));eye=np.array((eye[0]*np.cos(an)-eye[1]*np.sin(an),eye[0]*np.sin(an)+eye[1]*np.cos(an),eye[2]))
    c=Cam(eye,mix((0,4,9.6),(0,16,9.5),w),31+7*w-(9*float(CAM(cl(col/1.3))) if col is not None else 0),W=1080,H=1920,shift=(0,210-(90*float(CAM(cl(col/1.3))) if col is not None else 0)))
    k1=spr(t-2.0-D1,.78,6.5);k2=spr(t-3.5-D2,.74,7.5);fl=1.
    if col is not None:q=1-FLOW(np.clip((col-.0)/.95,0,1));k1=k1*q;k2=k2*q;fl=1-float(sm(col/.5))
    o1=(E1*.34*k1[:,None]).astype(np.float32);o2=(E2*.44*k2[:,None]).astype(np.float32);p=a.P[a.b]+o1[I1]+o2[I2]
    i,Z=render(c,p,a.C[a.b],bgmix(float(sm(t/.8))),ps=.034,ss=2,edl=9,minr=.55);lo=LO
    f0=float(sm((t-1.0)/.4)*(1-sm((t-2.0)/.35)));f1=float(sm((t-2.0)/.25)*(1-sm((t-3.5)/.35)))*fl;f2=float(sm((t-3.5)/.3))*fl
    if f0>.01:g=9*(1-float(spr(t-1.0,.8,8.)));i=edges(i,c,[lo-g/2],36.+g,f0,Z,4)
    if f1>.01:i=edges(i,c,(M1+o1)[V1],18.,f1,Z,3)
    if f2>.01:i=edges(i,c,(M2+o1[PA]+o2)[V2],9.,f2*.95,Z,2,.1)
    j=np.argmax(np.where(V2,M2[:,2]-M2[:,1]*.6-M2[:,0]*.3,-99));h=(M2+o1[PA]+o2)[j]+np.array((0,0,9.));return i,Z,c,c.proj(h)[0][:2]
GR=np.clip(1-(np.arange(1920)-420)/430,0,1)[:,None,None]
def scrim(i,col,k=.84):h=850;g=GR[:h]*k;i[:h]=(i[:h]*(1-g)+col*g).astype(np.uint8);return i
# ---- textos, no ritmo estimado da fala
tA=Tag('#NUVEMDEPONTOS');wA=Words('Cada ponto | é uma medida.',80,262,124,t0=.45);cA=Chip('Posição e cor','target')
tB=Tag('#COMOFUNCIONA');wB=Words('O Nebula divide | a nuvem em blocos.',80,262,104,t0=.55);wB2=Words('Só carrega o que você está vendo.',80,504,50,'Outfit-Light',t0=3.7);cB=Chip('Um bloco, um arquivo menor','cube')
def fA(t):
    i,c=scA(t);i=np.ascontiguousarray(i);scrim(i,TT);tA.draw(i,t,.12,5.0);wA.draw(i,t,4.75)
    cA.draw(i,t,1.15,2.75,c.proj(HP)[0][:2],0,0) if 0 else cA.draw(i,t,1.0,2.7,(q:=c.proj(HP)[0][:2]),min(max(q[0]+90,80),1000-cA.w),q[1]+130);return i
def ovB(i,t,out=99.):tB.draw(i,t,.1,out);wB.draw(i,t,out);wB2.draw(i,t,out+.08)
def fB(t):
    i,Z,c,h=scB(t);i=np.ascontiguousarray(i);scrim(i,TT+(TF-TT)*float(sm(t/.8)),.6);ovB(i,t);return i
# ---- morfismo
import xml.dom.minidom as md
DOT=np.array([[float(e.getAttribute(k) or 1) for k in('cx','cy','r','fill-opacity')] for e in md.parse('assets/nebula-512.svg').getElementsByTagName('circle')])
MK=np.asarray(Image.open('t2/mark.png').split()[-1],np.float32)/255
S0,C0=980.,np.array((540.,880.));S1_,C1=236.,np.array((80+118.,560+118.));TM=.62
class Morph:
    def __init__(s):
        t0=T_B+TM+.35;i,Z,c,_=scB(t0,TM+.35);yy,xx=np.where(Z<1e8);r=np.random.default_rng(5);n=min(len(yy),420000);k=r.choice(len(yy),n,replace=False);yy,xx=yy[k],xx[k];z=Z[yy,xx];s.col=i[yy,xx].astype(np.float32)
        q=np.c_[(xx+.5-c.c[0])*z/c.f,(yy+.5-c.c[1])*z/c.f,z];s.P=(q@c.R+c.T).astype(np.float32)
        d=DOT;pr=d[:,2]**2*d[:,3]**1.0;j=r.choice(len(d),n,p=pr/pr.sum());th=r.random(n)*6.2832;R=d[j,2]*np.sqrt(r.random(n));T=np.c_[d[j,0]+R*np.cos(th),d[j,1]+R*np.sin(th)]
        def order(x,y,m=90):b=np.argsort(np.argsort(x,kind='stable'))*m//len(x);return np.lexsort((y,b))
        A=order(xx+r.normal(0,55,n),yy+r.normal(0,55,n));u=(T[:,0]-T[:,1]*.35)+r.normal(0,1.2,n);O=order(u,T[:,1]+T[:,0]*.35);s.T=np.empty((n,2),np.float32);s.T[A]=T[O];s.n=n
        s.dl=((yy-yy.min())/(np.ptp(yy))*.62+r.random(n)*.38).astype(np.float32);s.a=r.random(n).astype(np.float32);s.jt=r.normal(0,46,(n,2)).astype(np.float32);s.wt=r.uniform(.7,1.3,n).astype(np.float32)
    def pos(s,t,c):  # t desde o inicio do morfismo
        q=c.proj(s.P)[:,:2];e=FLOW(np.clip((t-s.dl*.95)/1.75,0,1))[:,None];tg=(s.T/100-.5)*S0+C0;p=q+(tg-q)*e;am=np.sin(np.pi*np.clip(e,0,1))**1.0
        x,y=p[:,0:1]*.0062,p[:,1:2]*.0062;v=np.c_[np.sin(y*1.7+t*1.4)+.55*np.sin(y*3.9-x*2.1+t),np.cos(x*1.5-t*1.1)+.55*np.cos(x*3.3+y*2.4-t)];ctr=C0-p;sw=np.c_[-ctr[:,1],ctr[:,0]]*.42
        return p+am*(s.jt+v*(62+120*s.a[:,None])+sw),e
    def draw(s,bg,t,c,al):
        acc=np.zeros((1920,1080,4),np.float32);N=3
        for k in range(N):
            p,e=s.pos(t-k/(30*N)*.7,c);col=(s.col+(WH-s.col)*sm((e-.15)/.7)).astype(np.float32);ws=(s.wt*(1.5+.6*np.sin(np.pi*e[:,0]))/N).astype(np.float32);p=np.ascontiguousarray(p,np.float32)
            LB.dust(ptr(p),ptr(col),ptr(ws),ctypes.c_long(s.n),1080,1920,ptr(acc))
        W=acc[:,:,3:];k=(1-np.exp(-1.25*W))*al;return (bg*(1-k)+acc[:,:,:3]/np.maximum(W,1e-4)*k).astype(np.uint8)
def mark(img,sz,c,al,col=WH):
    M=np.float32([[sz/1040,0,c[0]-sz/2],[0,sz/1040,c[1]-sz/2]]);h=int(sz)+4
    m=cv2.resize(MK,(int(sz),)*2,interpolation=cv2.INTER_AREA);blit(img,m,c[0]-sz/2,c[1]-sz/2,col,al)
def tile(img,sz,c,al=1.):
    n=int(sz);blit(img,rr(n,n,int(n*.22),1,0,2),c[0]-n/2,c[1]-n/2,TQ,al)
T0=TM;TX=T0+2.75;TT_=TX+.35;TL=TT_+.62  # nuvem pronta; ladrilho; vai para o lockup
LET=[];_f=FT('RobotoSlab-Bold',190)
for n_,ch in enumerate('nebula'):LET.append((tm(ch,'RobotoSlab-Bold',190)[0],352+_f.getlength('nebula'[:n_+1])-_f.getlength(ch)-n_*1.9))
tC=Tag('#CÓDIGOABERTO');wC=Words('Livre, aberto | e em evolução.',80,900,112,t0=TL+1.0);cC=Chip('github.com/eugeniomoreira-iaud/project-nebula','github-logo',35);TW=TL+4.1
def fM(t,mo):
    if t<T0+2.9:
        i,Z,c,_=scB(T_B+t,t);k=float(sm((t-T0-.3)/.35));bg=PAD['tf'];i=np.ascontiguousarray(i)
        if t>=T0+.3:
            i=cv2.addWeighted(i,1-k,bg,k,0) if k<1 else bg.copy();i=mo.draw(i,max(t-T0-.35,0),c,min(1,k*1.6))
        if t<1:scrim(i,TF,.6*(1-float(sm(t/.6))));ovB(i,T_B+t,T_B+.0)
    else:i=PAD['tf'].copy()
    x=float(sm((t-TX+.35)/.5));g=float(IO(cl((t-TL)/.95)));br=1+.012*np.sin((t-TX)*2.2)*(1-g);sz=S0*(S1_/S0)**g*br;ce=C0+(C1-C0)*np.array((float(IO(cl((t-TL)/.95))),float(IO(cl((t-TL-.04)/.9)))))
    if t>TT_:tile(i,max(sz*float(spr(t-TT_,.7,10)),4),ce)
    if x>0:
        mark(i,sz,ce,x,WH+(TT-WH)*float(sm((t-TT_)/.3)))
    for n,(m,xx) in enumerate(LET):
        u=(t-TL-.52-n*.055)
        if u>0:
            e=float(spr(u,.76,10));y=542-24;H_=m.shape[0];r=int((1-e)*200);q=np.zeros_like(m)
            if r>=0:q[r:]=m[:H_-r] if r<H_ else 0
            else:q[:r]=m[-r:]
            blit(i,q,xx-24,y,CR)
    tC.draw(i,t,TL+.75);wC.draw(i,t);cC.draw(i,t,TL+2.6,99,None,80,1214,TF)
    return i
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);QQ=54.;cx,cy=np.floor(xx/QQ),np.floor(yy/QQ);DD=np.hypot(xx-(cx+.5)*QQ,yy-(cy+.5)*QQ);DLY=(1920/QQ-cy+cx*.55);DLY/=DLY.max()
def wipe(b,u):e=float(bez(.45,0,.35,1)(u));r=np.clip((e*1.75-DLY*.75),0,1)**1.15*QQ*.78;k=np.clip(r-DD+.5,0,1)[:,:,None]*(r>0)[:,:,None];return (b*(1-k)+255*k).astype(np.uint8)
CARDS=[]
for lab,ls in(('Desenvolvimento',[('lina',800),('ufc',700)]),('Programa',[('doc',680),('cc',740)]),('Apoio',[('secult',740),('funcap',460)])):
    I=[Image.open(f'logos/big_{n}.png').convert('RGBA') for n,_ in ls];I=[np.asarray(x.resize((ww,round(x.height*ww/x.width)),Image.LANCZOS),np.float32) for x,(_,ww) in zip(I,ls)];CARDS.append((Head(lab),I))
TC=2.3
def fL(t):
    i=np.full((1920,1080,3),255,np.uint8);n=min(int(t//TC),2);u=t-n*TC;tg,I=CARDS[n];out=TC-.32 if n<2 else 99;tot=sum(x.shape[0] for x in I)+170;y=990-tot/2;tg.y=y-190;tg.draw(i,u,.05,out)
    for k,x in enumerate(I):
        v=u-.15-.13*k;e=float(spr(v,.8,8.5));q=IN(cl((u-out-.04*k)/.28));al=cl(v*4.5)*(1-q);s_=.94+.06*e-.03*q;h,w_=x.shape[:2]
        if al>0:
            z=cv2.resize(x,(int(w_*s_),int(h*s_)),interpolation=cv2.INTER_AREA);A=z[:,:,3:]/255*al;X=int(540-z.shape[1]/2);Y=int(y+(h-z.shape[0])/2+(1-e)*70-30*q);r=i[Y:Y+z.shape[0],X:X+z.shape[1]];r[:]=(r*(1-A)+z[:,:,:3]*A).astype(np.uint8)
        y+=x.shape[0]+170
    return i
if w in'ABM':a.init()
if w in'BM':blocks()
if w=='A':
    c,_=camA(1.);q=c.proj(a.P);vis=a.B&(a.C.min(1)>150)&(q[:,2]>.5)&(np.hypot(q[:,0]-400,q[:,1]-1150)<60);HP=a.P[vis][np.argmin(q[vis][:,2])]
mo=Morph() if w=='M' else None
F=dict(A=(fA,T_A),B=(fB,T_B),M=(lambda t:fM(t,mo) if t<TW else wipe(BASE,(t-TW)/1.0),TW+1.0),L=(fL,3*TC+.4))
f,D=F[w];BASE=fM(TW,mo) if w=='M' else None
if ST:
    for t in ST:Image.fromarray(np.ascontiguousarray(f(t))).save(f't2/{w}{t:05.2f}.jpg',quality=88)
else:
    p=enc(w+'2')
    for n in range(round(D*30)):p.stdin.write(np.ascontiguousarray(f(n/30)).tobytes())
    fin(p,w+'2')
