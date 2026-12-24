# exporta cloud.npz para LAZ (abre no Nebula). uso: exporta.py saida.laz fracao [so_igreja]
import sys,numpy as np,laspy
d=np.load(sys.argv[2]);P,C,K,B=d['P'],d['C'],d['K'],d['B'];f=float(sys.argv[3]);n=int(len(P)*f);m=np.arange(len(P))<n
if len(sys.argv)>4:m&=B
P,C,K=P[m],C[m],K[m];o=np.lexsort((np.floor(P[:,1]*2),np.floor(P[:,0]*2)));P,C,K=P[o],C[o],K[o]
h=laspy.LasHeader(point_format=7,version='1.4');h.scales=[.001]*3;h.offsets=[0,0,0];l=laspy.LasData(h);S=.76   # metros aproximados
l.x,l.y,l.z=P[:,0]*S,P[:,1]*S,P[:,2]*S;l.red,l.green,l.blue=(C[:,i].astype(np.uint16)*257 for i in range(3));l.classification=np.array([2,6,5,6,6],np.uint8)[K];l.write(sys.argv[1]);print(sys.argv[1],len(P))
