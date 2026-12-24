import os,re,subprocess,numpy as np,cv2;from PIL import Image,ImageDraw,ImageFont
FD='fonts/';FT=lambda n,z:ImageFont.truetype(FD+n+'.ttf',z)
H=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32);CR,DA,TF,TT,TQ,WH=map(H,('#FAF5C6','#FDD692','#2F6A62','#14322E','#64B6AC','#FFFFFF'))
cl=lambda x:min(max(x,0.),1.)
def bez(x1,y1,x2,y2):
    s=np.linspace(0,1,400);X=3*(1-s)**2*s*x1+3*(1-s)*s*s*x2+s**3;Y=3*(1-s)**2*s*y1+3*(1-s)*s*s*y2+s**3
    return lambda t:np.interp(t,X,Y)
CAM=bez(.65,0,.12,1);IO=bez(.6,0,.15,1);FLOW=bez(.5,0,.08,1);IN=bez(.6,0,.9,.4)
oe=lambda x:0. if x<=0 else 1. if x>=1 else (1-2**(-10*x))/(1-2**-10)
sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
def spr(t,z=.72,w=11.):t=np.maximum(t,0);d=w*np.sqrt(1-z*z);return 1-np.exp(-z*w*t)*(np.cos(d*t)+z*w/d*np.sin(d*t))
def blit(img,mask,x,y,col,a=1.):
    h,w=mask.shape;x0,y0=int(np.floor(x)),int(np.floor(y));fx,fy=x-x0,y-y0
    if fx>.02 or fy>.02:mask=cv2.warpAffine(mask,np.float32([[1,0,fx],[0,1,fy]]),(w+1,h+1));h,w=mask.shape
    X0,Y0,X1,Y1=max(x0,0),max(y0,0),min(x0+w,img.shape[1]),min(y0+h,img.shape[0])
    if X1<=X0 or Y1<=Y0:return
    k=(mask[Y0-y0:Y1-y0,X0-x0:X1-x0]*a)[:,:,None];r=img[Y0:Y1,X0:X1];r[:]=(r*(1-k)+col*k).astype(np.uint8)
def tm(s,f,z,tr=0.,pad=24):
    ft=FT(f,z);w=int(ft.getlength(s)+tr*z*len(s))+2*pad;i=Image.new('L',(w,int(z*1.35)+2*pad));d=ImageDraw.Draw(i)
    for k,c in enumerate(s):d.text((pad+ft.getlength(s[:k+1])-ft.getlength(c)+tr*z*k,pad),c,font=ft,fill=255)
    return np.asarray(i,np.float32)/255,ft.getlength(s)+tr*z*len(s)
class Words:
    def __init__(s,txt,x,y,z,f='Outfit-ExtraBold',w=920,t0=0.,lh=1.06,col=CR,rate=1.,center=False):
        s.z=z;s.col=col;ft=FT(f,z);sp=ft.getlength(' ')*.92;L=[[]];cx=0
        for q in txt.split(' '):
            if q=='|':L.append([]);cx=0;continue
            l=ft.getlength(q)*.985
            if cx+l>w and L[-1]:L.append([]);cx=0
            L[-1].append((q,cx,l));cx+=l+sp
        s.W=[];t=t0
        for k,ln in enumerate(L):
            ox=(w-(ln[-1][1]+ln[-1][2]))/2 if center and ln else 0
            for q,px,l in ln:
                d=(.15+.052*len(re.sub(r'\W','',q)))*rate;s.W.append((tm(q,f,z,-.012)[0],x+ox+px-24,y+k*z*lh-24,t,d));t+=d+(.22 if q[-1] in',.' else .02)
        s.end=t
    def draw(s,img,t,out=99.):
        for i,(m,x,y,t0,d) in enumerate(s.W):
            u=(t-t0)/.45
            if u<=0:continue
            e=oe(u);a=cl(u*2.4);dy=20*(1-e);b=6*(1-e);v=(t-out-.022*i)/.26
            if v>=1:continue
            if v>0:q=IN(v);a*=1-q;dy-=26*q;b+=5*q
            M=cv2.GaussianBlur(m,(0,0),b) if b>.35 else m
            blit(img,M,x,y+dy,(DA if s.col is CR else TF)+(s.col-(DA if s.col is CR else TF))*sm((t-t0-d)/.4),a)
class Tag:  # tag dos posts: caixa alta, 800, +0,08em, fio embaixo
    def __init__(s,txt,y=150,z=26,x=80,col=DA,center=False):s.m,s.w=tm(txt,'JetBrainsMono-Bold',z,.02);s.w-=.02*z;s.y,s.z,s.col=y,z,col;s.x=(1080-s.w)/2 if center else x
    def draw(s,img,t,t0=0.,out=99.):
        u=t-t0
        if u<=0:return
        v=cl((t-out)/.3);e=oe(u/.6);a=1-sm(v);k=int(s.x);w=int(s.w*e*(1-IN(v)));y=int(s.y+s.z*1.26+12)
        if w>0:cv2.rectangle(img,(k,y),(k+w,y+2),tuple(float(c) for c in s.col),-1)
        e2=oe((u-.12)/.55);h=int(s.z*1.26);cut=int(24+h);m=s.m.copy();dy=(1-e2)*h
        n=np.zeros_like(m);r=int(dy);n[r:]=m[:len(m)-r] if r else m;n[cut:]=0;blit(img,n,s.x-24,s.y-24,s.col,a)
def rr(w,h,r,fill,lw=0,S=4):
    i=Image.new('L',(w*S,h*S));ImageDraw.Draw(i).rounded_rectangle((0,0,w*S-1,h*S-1),r*S,fill=255 if fill else 0,outline=255,width=(lw or 1)*S);return np.asarray(i.resize((w,h),Image.LANCZOS),np.float32)/255
class Chip:  # etiqueta de contorno dos posts, com guia ate o ponto
    def __init__(s,txt,ic,z=36,fg=CR,ac=DA):
        s.fg,s.ac=fg,ac
        s.t,tw=tm(txt,'Outfit-Light',z);s.i=np.asarray(Image.open(f't2/ic_{ic}.png').split()[-1],np.float32)/255;s.w=int(tw)+24+44+12+24;s.h=66;s.z=z;s.f=rr(s.w,s.h,12,1);s.o=rr(s.w,s.h,12,0,3)
    def draw(s,img,t,t0,out,p,x,y,bg=TT):
        u=t-t0
        if u<=0 or t>out+.3:return
        v=IN(cl((t-out)/.28));a=cl(u*4)*(1-v);e=oe((u-.05)/.45)
        if p is not None:
            r=11+26*(1-oe(u/.5));q=(int(p[0]*16),int(p[1]*16));o=img.copy();cv2.circle(o,q,int(r*16),tuple(map(float,s.ac)),4,cv2.LINE_AA,4);cv2.circle(o,q,5*16,tuple(map(float,s.ac)),-1,cv2.LINE_AA,4)
            ex,ey=(x if x>p[0] else x+s.w),y+s.h/2;d=np.hypot(ex-p[0],ey-p[1]);k=r/d;A=(p[0]+(ex-p[0])*k,p[1]+(ey-p[1])*k);E=(A[0]+(ex-A[0])*e,A[1]+(ey-A[1])*e);cv2.line(o,(int(A[0]*16),int(A[1]*16)),(int(E[0]*16),int(E[1]*16)),tuple(map(float,s.ac)),3,cv2.LINE_AA,4);cv2.addWeighted(o,a,img,1-a,0,img)
        e=oe((u-.22)/.5);a=cl((u-.22)*5)*(1-v);x+=(1-e)*(-24 if p is not None and x>p[0] else 24)
        blit(img,s.f,x,y,bg,a*.94);blit(img,s.o,x,y,s.fg,a);blit(img,s.i,x+24,y+11,s.fg,a);blit(img,s.t,x+24+44+12-24,y+(s.h-s.z*1.26)/2-24,s.fg,a)
def enc(n):return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p',f'mv/{n}.tmp.mp4'],stdin=subprocess.PIPE)
def fin(p,n):
    p.stdin.close()
    if p.wait()==0:os.replace(f'mv/{n}.tmp.mp4',f'mv/{n}.mp4')
PAD={n:np.asarray(Image.open(f't2/pad_{n}.png').convert('RGB')) for n in('tf','tt','cr')}

class Head:  # titulo dos cartoes: Outfit Black, centralizado, sem fio
    def __init__(s,txt,y=300,z=42,col=TT):s.m,s.w=tm(txt,'Outfit-Black',z,-.005);s.y,s.col=y,col;s.x=(1080-s.w)/2
    def draw(s,img,t,t0=0.,out=99.):
        u=t-t0
        if u<=0:return
        e=oe(u/.6);v=IN(cl((t-out)/.28));blit(img,s.m,s.x-24,s.y-24+18*(1-e)-20*v,s.col,cl(u*4)*(1-v))
