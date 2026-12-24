exec(open('morf.py').read().split("\nif __name__=='__main__':")[0])
# (versao, alteracoes acumuladas) lido do git em 23/12/2026
VS=[('0.1',174),('0.1.1',178),('0.2',420),('0.3',719),('0.4',725),('0.5',756),('0.6',803),('0.6.1',806),('0.6.2',809),('0.6.3',815),('0.6.4',819),('0.6.5',821),('0.6.6',830),('0.6.7',845)]
NC=845;GA=np.pi*(3-np.sqrt(5));CV=np.array((540.,1130.));TAG={n:v for v,n in VS};MAJ={'0.1','0.2','0.3','0.4','0.5','0.6'}
def disc(im,p,r_,c_,a_):p,r_,c_,a_=(np.ascontiguousarray(z,np.float32) for z in(p,r_,c_,a_));LB.discs(ptr(p),ptr(r_),ptr(c_),ptr(a_),ctypes.c_long(len(r_)),1080,1920,ptr(im))
LBL={v:tm(v,'JetBrainsMono-Bold',34) for v in MAJ}
GQ=1080/22;gy,gx=np.mgrid[0:39,0:22];GRID=np.c_[(gx.ravel()+.5)*GQ,(gy.ravel()+.5)*GQ+2]
_k=np.argsort(np.abs(np.arange(len(GRID))%66-33)+.001*np.arange(len(GRID)))[-(len(GRID)-NC):];GRID=np.delete(GRID,_k,0)   # sobram exatamente 845
GDL=lambda x,y:(1-y/1920+.45*x/1080)/1.45
class E14:   # cena 14 com o pontilhado que deixa os pontos na tela
    dur=5.;W=.75
    def __init__(s):
        S14.wipe=None;s.s=S14();s.s.o=4.2;cx,cy=np.floor(xx0/GQ),np.floor((yy0-2)/GQ);s.d=np.hypot(xx0-(cx+.5)*GQ,yy0-(cy+.5)*GQ-2);s.l=GDL((cx+.5)*GQ,(cy+.5)*GQ)
    def frame(s,t):
        i=s.s.frame(t);u=(t-s.dur+s.W)/(s.W-1/30)
        if u<=0:return i
        e=float(bez(.42,0,.45,1)(cl(u)));f=lambda l:np.clip(e*1.7-l*.7,0,1);R=f(s.l)**1.1*GQ*.78;k=(np.clip(R-s.d+.5,0,1)*(R>0))[:,:,None];o=(i*(1-k)+PAD['tf']*k).astype(np.float32)
        g=f(GDL(GRID[:,0],GRID[:,1]));z=sm((g-.30)/.45);disc(o,GRID,V15.R0*z,np.tile(TQ,(NC,1)),.85*np.minimum(1,z*2));return np.clip(o,0,255).astype(np.uint8)
yy0,xx0=np.mgrid[0:1920,0:1080].astype(np.float32)
class V15:
    dur=5.95
    def __init__(s,morph=True,grade=False):
        s.gr=grade
        s.T=Tag('#CÓDIGOABERTO');s.W=Words('Livre, aberto | e em evolução.',80,240,92,t0=.62 if grade else .35);s.k=Chip('Cada ponto, uma mudança no código','stack');s.i=np.arange(1,NC+61)
        if morph:s.sc=S15();s.mo=M3(s.sc);s.img=s.mo.i;r=np.random.default_rng(8);n=s.mo.n;y=s.mo.S[:,1];s.dl=(((y.max()-y)/np.ptp(y))*.45+r.random(n)*.35).astype(np.float32);s.jt=r.normal(0,5,(n,2)).astype(np.float32);w_=np.ones(NC);w_[[k-1 for k in TAG]]=[14. if TAG[k] in MAJ else 4. for k in TAG];s.own=r.choice(NC,n,p=w_/w_.sum())
    # 1) a espiral surge inteira, com todos os pontos iguais; 2) os releases surgem um a um, em ordem, e afastam os vizinhos
    R0=5.4;T_REL=1.1;D_MAJ,D_MIN=.20,.08
    def raio(s,t):return np.array([max(float(spr(t-b,.66,10)),0) if t>b else 0 for b in s.tb])*np.where(s.mj,44.,16.)
    def simula(s,fim=5.8,dmin=19.):
        # colisao: cada ponto tende a sua casa, guarda distancia dos vizinhos e sai da frente dos releases
        from scipy.spatial import cKDTree
        ix=s.rk-1;r0=15.2*np.sqrt(NC-s.i+.6);h=np.c_[np.cos(s.i*GA),np.sin(s.i*GA)]*r0[:,None];p=h.copy();rel=np.zeros(NC,bool);rel[ix]=True;S_=[]
        for f in range(int(fim*60)):
            R=np.zeros(NC);R[ix]=s.raio(f/60);p+=(h-p)*np.where(R>6,.10,.06)[:,None]
            for _ in range(10):
                a_,b_=cKDTree(p).query_pairs(110,output_type='ndarray').T;rr=np.maximum(R[a_]+R[b_]+9.5,dmin);both=(R[a_]>0)&(R[b_]>0);d=p[a_]-p[b_];l=np.hypot(d[:,0],d[:,1])+1e-6;m=np.maximum(rr-l,0);z=m>0;a_,b_,d,l,m=a_[z],b_[z],d[z],l[z],m[z]
                wa=1+R[a_]**2/4;wb=1+R[b_]**2/4;u=d/l[:,None]*(m*.5)[:,None];np.add.at(p,a_,u*(2*wb/(wa+wb))[:,None]*.9);np.add.at(p,b_,-u*(2*wa/(wa+wb))[:,None]*.9)
            S_.append(p-h)
        s.sim=np.array(S_)
    def pts(s,t):
        if not hasattr(s,'tb'):
            s.rk=np.array(sorted(TAG));s.mj=np.array([TAG[k] in MAJ for k in s.rk]);s.i=np.arange(1,NC+1);x=s.T_REL;s.tb=[]
            for m in s.mj:s.tb.append(x);x+=s.D_MAJ if m else s.D_MIN
            s.tb=np.array(s.tb)
        g=float(spr(t-.2,.85,7.5)) if t>.2 else 0.;rad=15.2*np.sqrt(NC-s.i+.6)*(.90+.10*g);th=s.i*GA+.07*t+.30*(1-V(t,.1,1.6,CAM));p=CV+np.c_[np.cos(th),np.sin(th)]*rad[:,None]
        ix=s.rk-1;R=s.raio(t)
        if not hasattr(s,'sim'):s.simula()
        f=min(t*60,len(s.sim)-1.001);k=int(max(f,0));D=s.sim[k]*(1-f+k)+s.sim[k+1]*(f-k)   # deslocamento no referencial da espiral
        e=float(.07*t+.30*(1-V(t,.1,1.6,CAM)));co,se=np.cos(e),np.sin(e);p=p+np.c_[D[:,0]*co-D[:,1]*se,D[:,0]*se+D[:,1]*co];q=p[ix].copy()
        r_=np.full(NC,s.R0*g);c=np.tile(TQ,(NC,1)).astype(np.float32);al=np.full(NC,.85*cl((t-.2)*4));al[ix]=0
        if s.gr:
            if not hasattr(s,'mt'):
                from scipy.optimize import linear_sum_assignment
                from scipy.spatial.distance import cdist
                th_=s.i*GA+.05;h=CV+np.c_[np.cos(th_),np.sin(th_)]*(15.2*np.sqrt(NC-s.i+.6))[:,None];_,cj=linear_sum_assignment(cdist(h,GRID)**1.5);s.mt=GRID[cj];s.gd=GDL(s.mt[:,0],s.mt[:,1])*.22
            e=FLOW(np.clip((t-s.gd)/1.05,0,1))[:,None];d=p-s.mt;p=s.mt+d*e+np.c_[-d[:,1],d[:,0]]*np.sin(np.pi*e)*.22;r_=np.full(NC,s.R0);al=np.full(NC,.85);al[ix]=0;q=p[ix].copy();g=1.;s.base=1.
        s.rc=np.array([cl((t-b)*7) if t>b else 0 for b in s.tb]);s.g=g;return p,r_,c,al,q,R
    def frame(s,t,full=True):
        im=PAD['tf'].astype(np.float32).copy();te=3.75;p,r_,c,al,q,R=s.pts(t);k=S(t,te,te+.45);disc(im,p,r_*(1-.6*k),c,al*(1-k))
        o=np.argsort(R);rc=s.rc[:,None];disc(im,q[o],np.maximum(R,s.R0*s.g)[o]*(1-.5*k),(TQ*(1-rc)+DA*rc)[o],((.85+.15*s.rc)*(1 if s.gr else cl((t-.2)*4))*(1-k))[o]);i=np.clip(im,0,255).astype(np.uint8)
        for a_ in np.where(s.mj)[0]:
            v=cl((R[a_]-24)/14)*(1-S(t,te,te+.25))
            if v>0:m,w_=NUM[TAG[s.rk[a_]]];blit(i,m,q[a_,0]-w_/2-24,q[a_,1]-24.5-24,TT,v)
        if t>te and hasattr(s,'mo'):
            u=t-te;mo=s.mo;e=FLOW(np.clip((u-s.dl)/1.0,0,1)).astype(np.float32)[:,None];P0=p.copy();P0[s.rk-1]=q;C0_=np.tile(TQ,(len(p),1)).astype(np.float32);C0_[s.rk-1]=DA;rr_=np.full(len(p),5.4);rr_[s.rk-1]=np.maximum(R*.45,5)
            w0=s.own%len(p);a0=(P0[w0]+s.jt/5*rr_[w0][:,None]*(1+5*S(u,0,.5))).astype(np.float32);d=mo.S-a0;am=np.sin(np.pi*e)*.28;pp=np.ascontiguousarray(a0+d*e+np.c_[-d[:,1],d[:,0]]*am,np.float32);cc=np.ascontiguousarray(C0_[w0]+(mo.c0-C0_[w0])*sm(e*1.1),np.float32);w_=np.full(mo.n,1.9*S(u,.0,.35),np.float32);acc=np.zeros((1920,1080,4),np.float32);LB.dust(ptr(pp),ptr(cc),ptr(w_),ctypes.c_long(mo.n),1080,1920,ptr(acc));W=acc[:,:,3:];h=1-np.exp(-1.25*W);i=np.clip(i*(1-h)+acc[:,:,:3]/np.maximum(W,1e-4)*h,0,255).astype(np.uint8);f=S(u,1.45,1.85)
            if f>0:i=cv2.addWeighted(i,1-f,s.img,f,0)
        s.T.draw(i,t,.45 if s.gr else .05,te-.1);s.W.draw(i,t,te-.1);
        if not hasattr(s,'lg'):s.lg=[tm(x,'Outfit-Light',38) for x in('Mudança no código','Versão lançada')]
        W_=[s.lg[0][1]+34,s.lg[1][1]+58];x=(1080-sum(W_)-70)/2
        for n,(m,w_) in enumerate(s.lg):
            v=t-(.6,1.1)[n];al=cl(v*4)*(1-S(t,te-.1,te+.15))
            if al>0:rd=(7,19)[n]*float(spr(v,.6,11));o=i.astype(np.float32);disc(o,np.array([[x+(8,20)[n],1716]]),np.array([rd]),np.array([(TQ,DA)[n]]),np.array([al]));i=np.clip(o,0,255).astype(np.uint8);blit(i,m,x+(34,58)[n]-24,1716-25-24,CR,al)
            x+=W_[n]+70
        return i
NUM={v:tm(v,'JetBrainsMono-Bold',39) for v in MAJ}
def aneis():
    im=PAD['tf'].astype(np.float32).copy();p0=0;P_=[];C_=[];R_=[]
    for k,(v,n) in enumerate(VS):
        m=n-p0;p0=n;rad=70+29*k;th=np.arange(m)/m*2*np.pi+k;j=np.random.default_rng(k).normal(0,5,m);P_.append(CV+np.c_[np.cos(th),np.sin(th)]*(rad+j)[:,None]);C_.append(np.tile(DA if v in MAJ else CR,(m,1)));R_.append(np.full(m,4.5))
    disc(im,np.concatenate(P_),np.concatenate(R_),np.concatenate(C_),np.ones(NC)*.95);i=im.clip(0,255).astype(np.uint8);return i
def linha():
    i=PAD['tf'].copy();X=200;Y=np.linspace(620,1640,7);D=['10 dez','12 dez','17 dez','17 dez','17 dez','18 dez']
    for y in np.arange(Y[0],Y[-1]+90,17):cv2.rectangle(i,(X-4,int(y)-4),(X+4,int(y)+4),tuple(map(float,CR)),-1)
    for k in range(6):
        y=Y[k];blit(i,rr(44,44,10,1),X-22,y-22,DA);m,_=tm(f'0.{k+1}','Outfit-ExtraBold',84);blit(i,m,300-24,y-56-24,CR);m,_=tm(D[k],'Outfit-Light',40);blit(i,m,640-24,y-26-24,CR)
    blit(i,rr(44,44,10,0,4),X-22,Y[6]-22,DA);m,_=tm('em curso','Outfit-Light',56);blit(i,m,300-24,Y[6]-36-24,CR);return i

# r = cena aprovada (mv/V15n.mp4) | s T.. = quadros | g = variante 4b, em que o pontilhado vira a espiral (mv/V14g, mv/V15g) | sg, e = quadros da variante
if __name__=='__main__':
    print('discos do simbolo',len(DOT));init();sc=V15(grade=w in('g','sg'))
    def cab(i,ch):Tag('#CÓDIGOABERTO').draw(i,9,0);Words('Livre, aberto | e em evolução.',80,240,92,t0=0).draw(i,9);return i
    if w=='e':
        e_=E14();
        for f in ST:Image.fromarray(e_.frame(f)).save(f't2/v/e{int(f*1000):05d}.jpg',quality=88)
    elif w=='g':
        for nm,z in(('V14g',E14()),('V15g',sc)):
            p=enc(nm)
            for n in range(round(z.dur*30)):p.stdin.write(np.ascontiguousarray(z.frame(n/30)).tobytes())
            fin(p,nm)
    elif w in('s','sg'):
        for f in ST:Image.fromarray(sc.frame(f)).save(f't2/v/v{int(f*1000):05d}.jpg',quality=88)
        Image.fromarray(cab(aneis(),0)).save('t2/v/w1.jpg');Image.fromarray(cab(linha(),0)).save('t2/v/w2.jpg')
    else:
        p=enc('V15n')
        for n in range(round(sc.dur*30)):p.stdin.write(np.ascontiguousarray(sc.frame(n/30)).tobytes())
        fin(p,'V15n')
