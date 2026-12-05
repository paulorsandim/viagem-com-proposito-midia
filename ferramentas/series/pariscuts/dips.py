import sys, numpy as np, scipy.io.wavfile as w
sr,x=w.read(sys.argv[1]); x=x.astype(float)/32768
a,b=float(sys.argv[2]),float(sys.argv[3]); hop=int(sr*0.05)
seg=x[int(a*sr):int(b*sr)]
r=[20*np.log10(np.sqrt((seg[i:i+hop]**2).mean())+1e-6) for i in range(0,len(seg)-hop,hop)]
print(' '.join('%.2f:%d'%(a+i*0.05,v) for i,v in enumerate(r) if v<-30))
