import numpy as np,ctypes,cv2
L=ctypes.CDLL('./libsplat.so');f_=ctypes.c_float
def ptr(a):return a.ctypes.data_as(ctypes.c_void_p)
class Cam:
    def __init__(s,eye,tgt,fov=40,W=1920,H=1080,ortho=None,shift=(0,0)):
        s.W,s.H=W,H;s.T=np.array(eye,np.float32);d=np.array(tgt,float)-eye;d/=np.linalg.norm(d);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d)
        s.R=np.array([r,-u,d],np.float32);s.f=-ortho if ortho else W/2/np.tan(np.radians(fov/2));s.c=(W/2+shift[0],H/2+shift[1])
    def proj(s,p):
        q=(np.atleast_2d(np.asarray(p,float))-s.T)@s.R.T.astype(float);k=s.f/np.maximum(q[:,2],1e-3) if s.f>0 else -s.f*np.ones(len(q));return np.c_[s.c[0]+k*q[:,0],s.c[1]+k*q[:,1],q[:,2]]
def render(cam,P,C,bg,ps=.022,ss=2,edl=9,minr=.5,maxr=60,rad=None):
    W,H=cam.W*ss,cam.H*ss;img=np.empty((H,W,3),np.uint8);img[:]=0;Z=np.full((H,W),1e9,np.float32);P=np.ascontiguousarray(P,np.float32);C=np.ascontiguousarray(C,np.uint8);R=np.ascontiguousarray(cam.R)
    L.splat(ptr(P),ptr(C),ctypes.c_long(len(P)),ptr(R),ptr(cam.T),f_(cam.f*ss),f_(cam.c[0]*ss),f_(cam.c[1]*ss),W,H,f_(ps),f_(minr*ss),f_(maxr*ss),ptr(img),ptr(Z))
    if edl:L.edl(ptr(Z),ptr(img),W,H,rad or ss,f_(edl),int(cam.f<0))
    e=Z>1e8
    if isinstance(bg,np.ndarray):b=cv2.resize(bg,(W,H));img[e]=b[e]
    else:img[e]=bg
    return cv2.resize(img,(cam.W,cam.H),interpolation=cv2.INTER_AREA),Z[::ss,::ss]
def hexc(h):return tuple(int(h[i:i+2],16) for i in(1,3,5))
def line(img,cam,a,b,col,w=2,Z=None,alpha=1.,hid=.18,n=160,near=.3):
    a,b=np.array(a,float),np.array(b,float);t=np.linspace(0,1,n+1)[:,None];p=cam.proj(a+(b-a)*t);H,W=img.shape[:2];ov={}
    for i in range(n):
        if min(p[i,2],p[i+1,2])<near and cam.f>0:continue
        m=(p[i]+p[i+1])/2;x,y=int(m[0]),int(m[1])
        if not(-50<x<W+50 and -50<y<H+50):continue
        vis=1
        if Z is not None and 0<=x<W and 0<=y<H and Z[y,x]<m[2]-.15:vis=hid
        ov.setdefault(vis,[]).append((p[i,:2],p[i+1,:2]))
    for vis,segs in ov.items():
        x=np.array(segs);x0=np.floor(x.min((0,1))-w-2).astype(int).clip(0);x1=np.ceil(x.max((0,1))+w+2).astype(int);x1=np.minimum(x1,[W,H])
        if (x1<=x0).any():continue
        r=img[x0[1]:x1[1],x0[0]:x1[0]];o=r.copy()
        for q in segs:cv2.line(o,*[tuple(int(round(v*16)) for v in (e-x0)) for e in q],col,w,cv2.LINE_AA,4)
        A=alpha*vis;cv2.addWeighted(o,A,r,1-A,0,r)
def cube(img,cam,lo,hi,col,w=2,Z=None,**k):
    lo,hi=np.array(lo,float),np.array(hi,float)
    for ax in range(3):
        o=[i for i in range(3) if i!=ax]
        for s in(0,1):
            for t in(0,1):
                a=lo.copy();a[o[0]]=hi[o[0]] if s else lo[o[0]];a[o[1]]=hi[o[1]] if t else lo[o[1]];b=a.copy();b[ax]=hi[ax];line(img,cam,a,b,col,w,Z,**k)
def save(n,img):cv2.imwrite(f'out/{n}.jpg',img[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,90])
def load():
    d=np.load('cloud.npz');return [d[k] for k in 'PCKB']
