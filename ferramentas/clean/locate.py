import sys, subprocess, numpy as np, json
SR=4000
SPD=float(sys.argv[4]) if len(sys.argv)>4 else 1.0
def wav(path, t=None):
    cmd=['ffmpeg','-v','error','-i',path]+(['-t',str(t)] if t else [])+(['-af','atempo=%f'%(1/SPD)] if SPD!=1 else [])+['-ac','1','-ar',str(SR),'-f','s16le','-']
    return np.frombuffer(subprocess.check_output(cmd),np.int16).astype(np.float32)
L=np.load(sys.argv[1]); R0=float(sys.argv[5]) if len(sys.argv)>5 else 0; R1=float(sys.argv[6]) if len(sys.argv)>6 else len(L)/SR; L=L[int(R0*SR):int(R1*SR)]; END=float(sys.argv[3]); C=wav(sys.argv[2],END); END=END*SPD
N=1<<int(np.ceil(np.log2(len(L)+SR*4))); FL=np.fft.rfft(L,N)
cs=np.concatenate([[0],np.cumsum(L.astype(np.float64)**2)])
def search(a,w):
    x=C[a:a+w]; x=x-x.mean()
    if np.sqrt((x**2).mean())<40: return None,0
    r=np.fft.irfft(FL*np.conj(np.fft.rfft(x,N)),N)[:len(L)-w]
    e=np.sqrt(np.maximum(cs[w:len(L)]-cs[:len(L)-w],1)[:len(r)])
    sc=r/(e*np.linalg.norm(x)); k=int(np.argmax(sc)); return k-a,sc[k]
def local(a,w,off,R=48):
    x=C[a:a+w]; x=x-x.mean(); nx=np.linalg.norm(x)
    if nx/np.sqrt(w)<40: return off,1.0  # silêncio: mantém
    best=(off,-1)
    for d in range(-R,R+1,2):
        k=a+off+d
        if k<0 or k+w>len(L): continue
        y=L[k:k+w]; y=y-y.mean(); c=float(x@y/(nx*np.linalg.norm(y)+1e-9))
        if c>best[1]: best=(off+d,c)
    return best
W=SR; ST=SR//4; a=0; cur=None; res=[]
while a+W<=len(C):
    if cur is not None:
        o,c=local(a,W,cur)
        if c>0.7: cur=o; res.append((a,cur)); a+=ST; continue
    o,s=search(a,W)
    if o is not None and s>0.7: cur=o; res.append((a,cur))
    a+=ST
segs=[]
for a,off in res:
    if segs and abs(segs[-1][2]-off)<=60: segs[-1][1]=a+W
    else: segs.append([a,a+W,off])
segs=[s for s in segs if s[1]-s[0]>=int(1.2*SR)]
# fronteiras: ponto de troca por blocos de 20 ms
B=SR//50
def err(b,off):
    x=C[b:b+B]; k=b+off
    if k<0 or k+B>len(L): return 1e18
    y=L[k:k+B]; g=np.dot(x,y)/(np.dot(y,y)+1e-9); return float(((x-g*y)**2).sum())
for i in range(len(segs)-1):
    o1,o2=segs[i][2],segs[i+1][2]
    lo=max(segs[i][0],min(segs[i][1],segs[i+1][0])-int(1.2*SR)); hi=min(len(C)-B,max(segs[i][1],segs[i+1][0])+int(0.3*SR))
    bs=list(range(lo,hi,B)); e1=np.array([err(b,o1) for b in bs]); e2=np.array([err(b,o2) for b in bs])
    tot=[e1[:j].sum()+e2[j:].sum() for j in range(len(bs)+1)]; j=int(np.argmin(tot))
    sp=bs[j] if j<len(bs) else hi; segs[i][1]=sp; segs[i+1][0]=sp
segs[0][0]=0; segs[-1][1]=len(C)
bad=[]
for t in range(int(END)):
    a=t*SR
    if a+SR>len(C): break
    s=[x for x in segs if x[0]<=a<x[1]]
    if not s or local(a,SR,s[0][2],48)[1]<0.6: bad.append(t)
print(json.dumps([[s/SR/SPD,e/SR/SPD,(s+o)/SR+R0] for s,e,o in segs])); print('BAD',bad)
