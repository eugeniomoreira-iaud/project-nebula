# video curto de teste: os pontos formam a igreja e a camera contorna a torre
import sys;sys.path.insert(0,'.');from r import *;import subprocess
from PIL import Image
from scipy.interpolate import PchipInterpolator,CubicSpline
d=np.load('almofala.npz');P,C,B=d['P'],d['C'],d['B'];m=(np.abs(P[:,0])<48)&(P[:,1]<62);P,C,B=P[m],C[m],B[m]
BG=np.asarray(Image.open('t2/pad_tt.png').convert('RGB'));TT=np.array([20,50,46.],np.float32);D=11.;rg=np.random.default_rng(9);n=len(P);U=rg.random(n,dtype=np.float32)
nm=int(n*.42);p0,c0=P[:nm],C[:nm];u0=U[:nm];z=np.clip(p0[:,2]/21,0,1);dl=(.52*z+.22*np.clip(np.hypot(p0[:,0],p0[:,1]-6)/50,0,1)+.26*u0).astype(np.float32);x,y,h=p0.T
of=np.c_[np.sin(y*.19+h*.31+1.3)*7+(u0-.5)*8,np.cos(x*.17-h*.27)*7,np.sin(x*.23+y*.13)*4+6+u0*5].astype(np.float32)
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
# trajeto unico, sem paradas: baixo e a direita -> frente -> alto e a esquerda, junto a torre
T=[0,3.6,7.2,11.];E_=CubicSpline(T,[(27,-37,4.5),(9,-46,6.5),(-21,-36,13.5),(-27,-17,18)],bc_type='clamped');A_=CubicSpline(T,[(0,3,8.6),(-.5,3,8.7),(-1.5,5,8.2),(-1.2,6.5,7.6)],bc_type='clamped')
def frame(t):
    c=Cam(E_(t),A_(t),34,W=1080,H=1920,shift=(0,40))
    if t<4.:
        w=1-(1-np.clip((t+.35-2.1*dl)/1.7,0,1))**3;k=u0<.35+.65*sm((t-1.2)/2.4);p=p0[k]+of[k]*(1-w[k])[:,None];cc=(c0[k]*(.6+.4*w[k])[:,None]+TT*(.4-.4*w[k])[:,None]).astype(np.uint8)
        a=render(c,p,cc,BG,ps=.030,ss=2,edl=4.5*float(sm((t-.8)/2.4)),minr=.55,maxr=3)[0]
        if t<3.2:return a
        f=float(sm((t-3.2)/.8));b=render(c,P,C,BG,ps=.024,ss=2,edl=4.5,minr=.55,maxr=6)[0];return cv2.addWeighted(a,1-f,b,f,0)
    return render(c,P,C,BG,ps=.024,ss=2,edl=4.5,minr=.55,maxr=6)[0]
if __name__=='__main__':
    if sys.argv[1]=='s':
        o=[cv2.resize(frame(float(a)),(540,960),interpolation=3) for a in sys.argv[2:]];cv2.imwrite('almofala-quadros.jpg',np.hstack(o)[:,:,::-1],[1,88])
    else:
        a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',o],stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(np.ascontiguousarray(frame(i/30)).tobytes())
        p.stdin.close();p.wait()
