import sys;from r import *
Hx=dict(creme='#FAF5C6',damasco='#FDD692',turq='#64B6AC',tf='#2F6A62',tt='#14322E');G={k:hexc(v) for k,v in Hx.items()}
def init():
    global P,C,U,B,b,O1,O2
    d=np.load('cloud.npz');K=d['K'];B=d['B'];U=np.random.default_rng(1).random(len(B),dtype=np.float32);k=(U<.42)
    P=d['P'][k];C=d['C'][k];B=B[k];U=U[k]/.42
    lo=np.array((-18,-1.4,-.9),np.float32);b=B&((P>lo)&(P<lo+36)).all(1)&(np.abs(P[:,0])<13);p=P[b];mid=np.array((0,16.6,17.1),np.float32)
    c1=lo+(np.floor((p-lo)/18)+.5)*18;c2=lo+(np.floor((p-lo)/9)+.5)*9;O1=(c1-(lo+18)).astype(np.float32);O2=(c2-c1).astype(np.float32)
s=lambda x:(lambda t:t*t*t*(t*(6*t-15)+10))(min(max(x,0),1))
mix=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
def A(t,ss=2):  # 0..5
    e=s((t-.5)/4.2);e2=e**1.5
    eye=mix((-6.6,-2.3,6.4),(-25,-43,9),e2);tgt=mix((-3.2,-.2,8.4),(0,4,9.6),s((t-.4)/3.2));c=Cam(eye,tgt,46-15*e,W=1080,H=1920,shift=(0,60+150*e))
    dst=np.sqrt(((P-eye.astype(np.float32))**2).sum(1));lim=np.clip((dst/9.)**2*(.30+1.2*e),.05+.95*s((t-2.4)/2),1);m=U<lim
    if e<.75:m&=B&(P[:,1]<.45+40*s((t-2.6)/1.4))
    fade=s((t-2.6)/1.6);cc=C[m]
    if fade<1:
        g=~B[m];cc=cc.copy();cc[g]=(cc[g]*fade+np.array(G['tt'])*(1-fade)).astype(np.uint8)
    i,_=render(c,P[m],cc,G['tt'],ps=.012+.018*e,ss=ss,edl=9*s((t-2.4)/2),minr=.55,maxr=40);return i
def Bq(t,ss=2):  # 0..6
    w=s(t/1.6);eye=mix((-25,-43,9),(-60,-60,42),w);an=np.radians(9*(t/6));eye=np.array((eye[0]*np.cos(an)-eye[1]*np.sin(an),eye[0]*np.sin(an)+eye[1]*np.cos(an),eye[2]));c=Cam(eye,mix((0,4,9.6),(0,16,9.5),w),31+7*w,W=1080,H=1920,shift=(0,210))
    a1=.34*s((t-1.9)/1.1);a2=.42*s((t-3.2)/1.3);p=P[b]+O1*a1+O2*a2;i,Z=render(c,p,C[b],G['tf'],ps=.034,ss=ss,edl=9,minr=.55)
    lo=np.array((-18,-1.4,-.9));q=P[b][::7];mid=lo+18
    def cubes(sz,al):
        u,ct=np.unique(np.floor((q-lo)/sz).astype(int),axis=0,return_counts=True)
        for a,k in zip(u,ct):
            if k<60:continue
            l=lo+a*sz;ce=l+sz/2;c1=lo+(np.floor((ce-lo)/18)+.5)*18 if sz<36 else mid;o=(c1-mid)*a1+(ce-c1)*a2 if sz<36 else 0;cube(i,c,l+o,l+o+sz,G['damasco'],3 if sz>9 else 2,Z,hid=.22,alpha=al)
    f0=s((t-.9)/.5)*(1-s((t-1.9)/.4));f1=s((t-1.9)/.3)*(1-s((t-3.2)/.4));f2=s((t-3.2)/.4)
    if f0>.01:cubes(36.,f0)
    if f1>.01:cubes(18.,f1)
    if f2>.01:cubes(9.,f2*.95)
    return i
