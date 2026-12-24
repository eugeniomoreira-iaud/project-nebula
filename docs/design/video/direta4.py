# espiral dos releases -> simbolo do Nebula, um ponto para cada disco, sem passar pela igreja
exec(open('versoes4.py').read().split("\n# r = cena")[0])
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
rot=lambda v,a:np.c_[v[:,0]*np.cos(a)-v[:,1]*np.sin(a),v[:,0]*np.sin(a)+v[:,1]*np.cos(a)]
class Dir:
    te=5.3;TD=3.0;PHI=1.5*np.pi
    def __init__(s):
        s.v=V15(morph=False);s.v.frame(5.2);p,r_,c,al,q,R=s.v.pts(s.te);ix=s.v.rk-1;J=len(DOT)
        # 845 pontos; os 58 discos que faltam nascem da divisao dos releases
        P0=p.copy();P0[ix]=q;r0=np.full(NC,V15.R0);r0[ix]=R;rel=np.zeros(NC,bool);rel[ix]=True;mj=ix[s.v.mj];mn=ix[~s.v.mj];ex=np.r_[np.repeat(mj,8),mn,mn[:J-NC-8*len(mj)-len(mn)]];idx=np.r_[np.arange(NC),ex];assert len(idx)==J
        s.idx=idx;s.a=P0[idx]-CV;s.r0=r0[idx];s.rel=rel[idx];b=(DOT[:,:2]/100-.5)*S0;b_=rot(b,-s.PHI)
        i_,j_=linear_sum_assignment(cdist(s.a*.8,b_)**1.6);o=np.argsort(j_);s.i=i_[o]      # disco j recebe o ponto i[j], na ordem de desenho do simbolo
        s.A=s.a[s.i];s.B=b_;s.r0=s.r0[s.i];s.rel=s.rel[s.i];s.R=DOT[:,2]/100*S0;s.op=DOT[:,3];rho=np.hypot(*s.A.T);s.dl=.35*rho/rho.max();s.sp=.10*np.random.default_rng(1).random(J)
    def st(s,t):
        e=bez(.38,.04,.55,.97)(np.clip((t-s.dl-s.sp)/(s.TD-.45),0,1));f=float(bez(.36,0,.48,1)(cl(t/s.TD)));ph=s.PHI*f+.07*t*(1-f);tw=2.5*np.sin(np.pi*cl(t/s.TD))**2
        q=s.A*(1-e[:,None])+s.B*e[:,None];q=q*(1+.10*np.sin(np.pi*e))[:,None];rh=np.hypot(*q.T);a_=ph+tw*np.exp(-(rh/235.)**1.25);p=rot(q,a_)+CV+(C0-CV)*float(IO(cl(t/s.TD)))
        # mesma variavel e: aproxima e cresce ao mesmo tempo
        r_=s.r0+(s.R-s.r0)*e;c0=np.where(s.rel[:,None],DA,TQ);w=sm((e-.28)/.68)[:,None];c=c0+(WH-c0)*w;a0=np.where(s.rel,1.,.85);return p,r_,c,a0+(s.op-a0)*sm((e-.35)/.65)
    def draw(s,t,N=6):
        ac=None
        for k in range(N):
            im=PAD['tf'].astype(np.float32).copy();disc(im,*s.st(max(t-k/(30*N)*.6,0)));ac=im if ac is None else ac+im
        return np.clip(ac/N,0,255).astype(np.uint8)
    def sai(s,i,t):    # textos, legenda e numeros saem
        T_=s.te+t;s.v.T.draw(i,T_,.05,s.te-.1);s.v.W.draw(i,T_,s.te-.1);al=1-S(t,-.1,.15)
        if al>0:
            W_=[s.v.lg[0][1]+34,s.v.lg[1][1]+58];x=(1080-sum(W_)-70)/2
            for n,(m,w_) in enumerate(s.v.lg):o=i.astype(np.float32);disc(o,np.array([[x+(8,20)[n],1716]]),np.array([(7,19)[n]]),np.array([(TQ,DA)[n]]),np.array([al]));i=np.clip(o,0,255).astype(np.uint8);blit(i,m,x+(34,58)[n]-24,1716-25-24,CR,al);x+=W_[n]+70
        al=1-S(t,0,.22)
        if al>0:
            p,r_,*_=s.st(t)
            for n,k in enumerate(s.v.rk):
                if s.v.mj[n]:j=np.where(s.idx[s.i]==k-1)[0];c=p[j].mean(0);m,w_=NUM[TAG[k]];blit(i,m,c[0]-w_/2-24,c[1]-24.5-24,TT,al)
        return i
class SD(SN):
    CH=11.8
    def __init__(s):s.d=Dir();s.T=Tag('#CÓDIGOABERTO');s.W=Words('Baixe, teste e conte | o que falhou.',80,900,92,t0=6.55);s.k=Chip('Link na bio','link-simple',38);s.D=4.62-Dir.TD;s.tw=12.3;s.dur=s.tw+1;s.b=None
    def frame(s,t):
        if t<Dir.TD:return s.d.sai(s.d.draw(t),t)
        if t<s.tw:return s.pure(t+s.D)
        if s.b is None:s.b=s.pure(s.tw+s.D)
        return wipe(s.b,t-s.tw)
if __name__=='__main__':
    sc=SD()
    if w=='s':
        for f in ST:Image.fromarray(np.ascontiguousarray(sc.frame(f))).save(f't2/v/d{int(f*1000):05d}.jpg',quality=90)
        Image.fromarray(sc.d.v.frame(5.29)).save('t2/v/d_antes.jpg',quality=90)
    else:
        p=enc('N17')
        for n in range(round(Dir.te*30)):p.stdin.write(np.ascontiguousarray(sc.d.v.frame(n/30)).tobytes())
        fin(p,'N17');p=enc('N18')
        for n in range(round(sc.dur*30)):p.stdin.write(np.ascontiguousarray(sc.frame(n/30)).tobytes())
        fin(p,'N18');print('ok',sc.dur)
