import sys, subprocess, numpy as np, json
SR=4000
def wav(path,t=None,af=None,ss=None):
    cmd=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss else [])+['-i',path]+(['-t',str(t)] if t else [])+(['-af',af] if af else [])+['-ac','1','-ar',str(SR),'-f','s16le','-']
    return np.frombuffer(subprocess.check_output(cmd),np.int16).astype(np.float32)
longf,cutf,END,SPD,R0,R1=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6])
L=wav(longf,R1-R0,'highpass=f=250,lowpass=f=1900',R0)
# corte na velocidade do longo
C=wav(cutf,END,('atempo=%f,'%(1/SPD) if SPD!=1 else '')+'highpass=f=250,lowpass=f=1900')
N=1<<int(np.ceil(np.log2(len(L)+SR*8))); FL=np.fft.rfft(L,N)
W=int(2.0*SR); ST=SR//4; out=[]
for a in range(0,len(C)-W,ST):
    x=C[a:a+W]*np.hanning(W)
    if np.sqrt((x**2).mean())<30: out.append((a,None,0)); continue
    X=np.fft.rfft(x,N); Pp=FL*np.conj(X); Pp/=np.abs(Pp)+1e-6
    r=np.fft.irfft(Pp,N)[:len(L)-W]; k=int(np.argmax(r)); sc=r[k]/(np.median(np.abs(r))*1+1e-9)
    out.append((a,k-a,float(sc)))
for a,o,sc in out[::4]: print(round(a/SR/SPD,2), None if o is None else round((a+o)/SR+R0,3), round(sc,1))
json.dump([(a,o,sc) for a,o,sc in out],open(sys.argv[7],'w'))
