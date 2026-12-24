exec(open('film3.py').read().split("\nif __name__=='__main__':")[0])
class M3:
    # lei unica: todo ponto tem raio r(u) e desloca-se ao "pai" com o MESMO u. Quantos restam = area do disco / r(u)^2.
    G=1.5
    def __init__(s,sc):
        i=sc.pic(sc.dur);c,Z=sc.cc,sc.Z;yy,xx=np.where(Z<1e8);r=np.random.default_rng(5);n=min(len(yy),420000);k=r.choice(len(yy),n,replace=False);yy,xx=yy[k],xx[k];s.i=i;s.n=n;s.S=np.c_[xx,yy].astype(np.float32);col=i[yy,xx].astype(np.float32)
        d=DOT;s.J=len(d);v=(d[:,:2]/100-.5)*S0;s.rho=np.hypot(v[:,0],v[:,1]);s.th=np.arctan2(v[:,1],v[:,0]);s.R=(d[:,2]/100*S0).astype(np.float32);s.op=d[:,3].astype(np.float32);s.b=(.6*(s.rho/s.rho.max())+.4*r.random(s.J)).astype(np.float32)
        ct=r.multinomial(n-60*s.J,(s.R**2)/(s.R**2).sum())+60;s.j=np.repeat(np.arange(s.J),ct);st=np.r_[0,np.cumsum(ct)[:-1]];s.k=np.arange(n)-st[s.j]
        o=r.normal(0,1,(n,2))*(44+.24*s.rho[s.j])[:,None];o[s.k==0]=0;o=o.astype(np.float32)
        s.lev=[1,4,14,50,170,10**9];s.par=np.zeros(n,int)
        for q in range(s.J):
            z=o[st[q]:st[q]+ct[q]];lo=1;L0=0
            for h in s.lev:
                hi=min(h+1 if h<10**9 else ct[q],ct[q])
                if lo>=hi:break
                c0=z[:lo];D=((z[lo:hi,None]-c0[None])**2).sum(2);s.par[st[q]+lo:st[q]+hi]=st[q]+D.argmin(1);lo=hi
        s.rel=o-o[s.par];s.rel[s.k==0]=0;s.thr=np.where(s.k==0,9.,(np.maximum(s.k,1)*2.4+.3)**(-.5/s.G)).astype(np.float32)
        s.ord=[];lo=1
        for h in s.lev:m=np.where((s.k>=lo)&(s.k<=h))[0];s.ord.append(m);lo=h+1
        T=s.pj(.95)[s.j]+o
        def order(x,y,h=90):b=np.argsort(np.argsort(x,kind='stable'))*h//len(x);return np.lexsort((y,b))
        A=order(xx+r.normal(0,60,n),yy+r.normal(0,60,n));O=order(T[:,0],T[:,1]);p=np.empty(n,int);p[O]=A;s.S=s.S[p];s.col=col[p];tn=np.array([CR,DA,(196,226,220),WH,AR],np.float32)[r.integers(0,5,n)];s.col=(s.col*.45+tn*.55).astype(np.float32);s.c0=col[p];y=s.S[:,1];s.dl=((y-y.min())/np.ptp(y)*.6+r.random(n)*.4).astype(np.float32);s.zo=np.argsort(-s.k,kind='stable')
    def ang(s,rho,t):
        F=float(bez(.40,0,.42,1)(cl((t-.2)/4.45)));tw=float(sm((t-.5)/1.7)*(1-bez(.42,0,.45,1)(cl((t-2.35)/2.3))));return -1.7*np.pi*(1-F)+3.3*tw*np.exp(-(rho/235.)**1.25)
    def pj(s,t):
        z=1+.24*(1-V(t,1.2,4.6,bez(.4,0,.5,1)));a_=s.th+s.ang(s.rho,t);return (C0+np.c_[np.cos(a_),np.sin(a_)]*(s.rho*z)[:,None]).astype(np.float32)
    def u(s,t):return bez(.36,.10,.62,.96)(np.clip((t-.75-.45*s.b)/3.35,0,1)).astype(np.float32)
    def pos(s,t):
        u=s.u(t)[s.j];h=np.clip(1-u/s.thr,0,1);h=h*h*(3-2*h);w=.75*t-1.2;c_,s_=np.float32(np.cos(w)),np.float32(np.sin(w));p=s.pj(t)[s.j].copy()
        f=s.rel*h[:,None];f=np.c_[f[:,0]*c_-f[:,1]*s_,f[:,0]*s_+f[:,1]*c_]
        for m in s.ord:
            if len(m):p[m]=p[s.par[m]]+f[m]
        e=FLOW(np.clip((t-s.dl*.75)/1.35,0,1)).astype(np.float32)[:,None]
        if e.min()<1:
            x,y=s.S[:,0:1]*.0062,s.S[:,1:2]*.0062;j=np.sin(np.pi*e);g=np.c_[np.sin(y*1.7+t*1.4)+.5*np.sin(y*3.9-x*2.1),np.cos(x*1.5-t*1.1)+.5*np.cos(x*3.3+y*2.4)];p=s.S+(p-s.S)*e+j*g*34
        return p.astype(np.float32),u,e[:,0]
    def draw(s,bg,t):
        p,u,e=s.pos(t);r_=.75+(s.R[s.j]-.75)*u**s.G;al=1-sm((u/s.thr-.86)/.14);live=al>.003;big=live&(r_>1.05);small=live&~big
        w_=np.clip(.18*e+.95*sm((u-.12)/.8),0,1)[:,None].astype(np.float32);m_=sm(e)[:,None].astype(np.float32);c=s.c0+(s.col-s.c0)*m_;c=c+(WH-c)*w_;im=bg.astype(np.float32)
        if small.any():
            acc=np.zeros((1920,1080,4),np.float32);N=5;q=np.ascontiguousarray(c[small],np.float32);w=(al[small]*(1.5+.5*np.sin(np.pi*e[small]))/N).astype(np.float32)
            for k in range(N):pp=np.ascontiguousarray((p if k==0 else s.pos(t-k/(30*N)*.8)[0])[small]);LB.dust(ptr(pp),ptr(q),ptr(w),ctypes.c_long(len(w)),1080,1920,ptr(acc))
            W=acc[:,:,3:];k=1-np.exp(-1.25*W);im=im*(1-k)+acc[:,:,:3]/np.maximum(W,1e-4)*k
        im=np.ascontiguousarray(im,np.float32)
        if big.any():
            o=s.zo[big[s.zo]];g=sm(u[o]/.8);A=al[o]*(.85*(1-g)+s.op[s.j[o]]*g);P_,R_,C_,A=(np.ascontiguousarray(z,np.float32) for z in(p[o],r_[o],c[o],A));LB.discs(ptr(P_),ptr(R_),ptr(C_),ptr(A),ctypes.c_long(len(o)),1080,1920,ptr(im))
        return np.clip(im,0,255).astype(np.uint8)
class SN(SM):
    def __init__(s):s.mo=M3(S15());s.T=Tag('#CÓDIGOABERTO');s.W=Words('Baixe, teste e conte | o que falhou.',80,900,92,t0=6.7);s.k=Chip('Link na bio','link-simple',38);s.tw=11.2;s.dur=s.tw+1.;s.b=None
    def pure(s,t):
        Tx=4.62;T1=Tx+.25;Tl=T1+.75
        if t<Tx:
            k=S(t,.02,.3);i=cv2.addWeighted(s.mo.i,1-k,PAD['tf'],k,0) if k<1 else PAD['tf'];i=s.mo.draw(i,t);return np.ascontiguousarray(i)
        i=PAD['tf'].copy();g=V(t,Tl,Tl+.95,IO);sz=S0*(S1_/S0)**g;ce=C0+(C1-C0)*np.array((g,V(t,Tl+.04,Tl+.94,IO)))
        if t>T1:tile(i,max(sz*float(spr(t-T1,.7,10)),4),ce)
        mark(i,sz,ce,1,WH+(TT-WH)*S(t,T1,T1+.3))
        for n,(m,xx) in enumerate(LET):
            u=t-Tl-.52-n*.055
            if u>0:
                e=float(spr(u,.76,10));h=m.shape[0];r=int((1-e)*200);q=np.zeros_like(m)
                if r>=0:q[r:]=m[:h-r] if r<h else 0
                else:q[:r]=m[-r:]
                blit(i,q,xx-24,518,CR)
        s.T.draw(i,t,Tl+.75);s.W.draw(i,t);s.k.draw(i,t,getattr(s,"CH",9.2),99,None,80,1156,TF);return i
if __name__=='__main__':
    init();sc=SN()
    if w=='s':
        for f in ST:Image.fromarray(sc.frame(f)).save(f't2/v/n{int(f*1000):05d}.jpg',quality=88)
    else:
        p=enc('V16n')
        for n in range(round(sc.dur*30)):p.stdin.write(np.ascontiguousarray(sc.frame(n/30)).tobytes())
        fin(p,'V16n')
