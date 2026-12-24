import sys,cv2,numpy as np
o=sys.argv[1];n=int(sys.argv[2]);I=[cv2.resize(cv2.imread(f),(378,672),interpolation=cv2.INTER_AREA) for f in sys.argv[3:]]
while len(I)%n:I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]))
