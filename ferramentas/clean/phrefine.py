# refina fronteiras: compara correlação local nos dois offsets. Uso: phrefine.py long cut END SPD R0 R1 segs.json
import sys,json,subprocess,numpy as np
SR=4000
def wav(path,t=None,af=None,ss=None):
    cmd=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss else [])+['-i',path]+(['-t',str(t)] if t else [])+(['-af',af] if af else [])+['-ac','1','-ar',str(SR),'-f','s16le','-']
    return np.frombuffer(subprocess.check_output(cmd),np.int16).astype(np.float32)
longf,cutf,END,SPD,R0,R1=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6])
segs=json.load(open(sys.argv[7]))
L=wav(longf,R1-R0,'highpass=f=250,lowpass=f=1900',R0)
C=wav(cutf,END,('atempo=%f,'%(1/SPD) if SPD!=1 else '')+'highpass=f=250,lowpass=f=1900')
def cor(a,w,off):
    best=-1
    for d in range(-12,13,2):
        k=a+off+d
        if k<0 or k+w>len(L) or a+w>len(C): continue
        x=C[a:a+w]-C[a:a+w].mean(); y=L[k:k+w]-L[k:k+w].mean()
        best=max(best,float(x@y/(np.linalg.norm(x)*np.linalg.norm(y)+1e-9)))
    return best
offs=[int(round((l-R0)*SR-s*SPD*SR)) for s,e,l in segs]
w=int(0.4*SR); st=int(0.05*SR)
for i in range(len(segs)-1):
    b=int(segs[i][1]*SPD*SR); lo=max(int(segs[i][0]*SPD*SR),b-int(1.5*SR)); hi=min(int(segs[i+1][1]*SPD*SR)-w,b+int(1.5*SR))
    ps=list(range(lo,hi,st)); d=[cor(p,w,offs[i])-cor(p,w,offs[i+1]) for p in ps]
    tot=[sum(d[:j])-sum(d[j:]) for j in range(len(ps)+1)]; j=int(np.argmax(tot)); sp=(ps[j] if j<len(ps) else hi)+w//2
    segs[i][1]=segs[i+1][0]=sp/SR/SPD
for i,(s,e,l) in enumerate(segs): segs[i][2]=R0+(s*SPD*SR+offs[i])/SR
print(json.dumps(segs))
