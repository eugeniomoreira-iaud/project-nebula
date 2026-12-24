# trilha provisoria: pad suave, pulso leve e acentos nas trocas de cena; sem amostras de terceiros
import numpy as np,sys,wave
sr=48000;D=[float(x) for x in sys.argv[2:]];T=sum(D);n=int(T*sr);t=np.arange(n)/sr;r=np.random.default_rng(4);L=np.zeros(n+sr*4);R=np.zeros(n+sr*4)
mt=lambda m:440*2**((m-69)/12)
def add(x,s,g,p=0.):
    i=int(s*sr);j=min(len(x),len(L)-i)
    if i<0 or j<=0:return
    L[i:i+j]+=x[:j]*g*np.sqrt((1-p)/2);R[i:i+j]+=x[:j]*g*np.sqrt((1+p)/2)
bpm=84;b=60/bpm;bar=4*b;CH=[(50,57,62,65,69),(46,53,58,62,65),(53,60,65,69,72),(48,55,60,64,67)]
cuts=np.cumsum([0]+D);mor=cuts[-3];wh=cuts[-2]
for k in range(int(T/bar)+1):
    s=k*bar;c=CH[k%4];l=int((bar+1.6)*sr);u=np.arange(l)/sr;e=np.clip(u/1.1,0,1)*np.clip((bar+1.6-u)/1.6,0,1)
    for q,m in enumerate(c):
        for d in(-.06,.07):f=mt(m+d);x=(np.sin(2*np.pi*f*u)+.28*np.sin(4*np.pi*f*u+.4)+.10*np.sin(6*np.pi*f*u))*e;add(x,s,.030 if q else .05,d*8)
    if s>4 and not(mor-.2<s<mor+2.6):
        for h,m in enumerate((c[2],c[4],c[3],c[4]+12 if k%2 else c[3]+12,c[4],c[3],c[2]+12,c[4])):
            w=int(1.1*sr);v=np.arange(w)/sr;add(np.sin(2*np.pi*mt(m+12)*v+1.1*np.exp(-v*9)*np.sin(2*np.pi*mt(m+12)*2*v))*np.exp(-v*4.6)*np.clip(v*300,0,1),s+h*b/2+r.normal(0,.004),.030+.012*(h%4==0),.5*np.sin(h*2.1))
    if s>10 and not(mor-.5<s<mor+3):
        for h in(0,2):w=int(.35*sr);v=np.arange(w)/sr;add(np.sin(2*np.pi*(46*v+9*(1-np.exp(-v*28))/2.2))*np.exp(-v*11),s+h*b,.17)
        for h in range(8):w=int(.05*sr);v=np.arange(w)/sr;z=r.normal(size=w);add(np.diff(z,prepend=0)*np.exp(-v*95),s+h*b/2,.010+.006*(h%2),.3)
def whoosh(l,g,s):
    w=int(l*sr);v=np.linspace(0,1,w);z=np.cumsum(r.normal(size=w));z-=np.convolve(z,np.ones(400)/400,'same');z/=np.abs(z).max();add(z*np.sin(np.pi*v**.7)**2,s,g,-.2)
for c in cuts[1:-3]:whoosh(.6,.06,c-.35)
whoosh(3.1,.13,mor+.1);whoosh(1.1,.09,wh-1)
for m,d in((50,0),(62,.02),(69,.04),(74,.06),(81,.08)):w=int(3.2*sr);v=np.arange(w)/sr;add(np.sin(2*np.pi*mt(m)*v)*np.exp(-v*1.5)*np.clip(v*200,0,1),mor+3.2+d,.075)
def rev(x):
    o=x.copy()
    for d,g in((.0297,.30),(.0411,.26),(.0713,.20),(.113,.16),(.171,.12),(.263,.08)):k=int(d*sr);o[k:]+=x[:-k]*g
    return o
o=np.stack([rev(L),rev(R)],1)[:n];o*=np.minimum(np.clip(t/1.2,0,1),np.clip((T-t)/2.2,0,1))[:,None];o=np.tanh(o/np.abs(o).max()*1.15)*.8
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o*32767).astype('<i2').tobytes());w.close()
