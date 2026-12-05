import cv2, numpy as np, sys, json, subprocess, re
src=sys.argv[1]; out=sys.argv[2]; CW=int(sys.argv[3]) if len(sys.argv)>3 else 864
# scene cuts
subprocess.run(['ffmpeg','-v','error','-i',src,'-vf','scale=480:270,scdet=threshold=10:sc_pass=1,metadata=print:file=_scd.txt','-an','-f','null','-'])
cuts=[float(x) for x in re.findall(r'lavfi.scd.time=([0-9.]+)',open('_scd.txt').read())]
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src],capture_output=True,text=True).stdout)
b=[0.0]+[c for c in cuts if c>0.3]+[dur]
# merge shots shorter than 0.5s into previous
B=[b[0]]
for x in b[1:]:
    if x-B[-1]<0.5 and x!=dur: continue
    B.append(x)
W,H=640,360; S=1920/W; FPS=5
det=cv2.FaceDetectorYN.create('/home/claude/models/yunet.onnx','',(W,H),0.6,0.3,50)
p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf',f'fps={FPS},scale={W}:{H}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
faces=[]
while True:
    buf=p.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    f=np.frombuffer(buf,np.uint8).reshape(H,W,3); _,fs=det.detect(f)
    faces.append([] if fs is None else [((x+w/2)*S,w*S) for x,y,w,h,*r in fs])
shots=[]
half=CW/2
def tgt(k):
    fs=sorted([q for q in faces[k] if q[1]>=150],key=lambda q:-q[1]) if k<len(faces) else []
    if not fs: return None
    if len(fs)>=2 and abs(fs[0][0]-fs[1][0])+(fs[0][1]+fs[1][1])/2<CW-60: return (fs[0][0]+fs[1][0])/2
    return fs[0][0]
def clampc(c): return min(max(c,half),1920-half)
for a,e in zip(B[:-1],B[1:]):
    ks=list(range(int(np.ceil(a*FPS)),min(len(faces),int(e*FPS)+1)))
    ts=[(k,tgt(k)) for k in ks]
    good=[(k,v) for k,v in ts if v is not None]
    if len(good)<5:
        shots.append([round(a,3),round(e,3),960.0,len(good)]); continue
    # segment: new segment when target deviates >220 px for >=1.6 s (8 samples)
    segs=[]; start=a; cur=[good[0][1]]; dev=[]
    for k,v in good[1:]:
        m=np.median(cur)
        if abs(v-m)>220:
            dev.append((k,v))
            if len(dev)>=8 and dev[-1][0]-dev[0][0]<=12:
                t0=dev[0][0]/FPS
                if t0-start>=2.0:
                    segs.append([start,t0,float(np.median(cur))]); start=t0
                cur=[d[1] for d in dev]; dev=[]
                continue
        else:
            dev=[]; cur.append(v)
    segs.append([start,e,float(np.median(cur))])
    for s0,e0,c in segs: shots.append([round(s0,3),round(e0,3),round(clampc(c),1),0])
json.dump(shots,open(out,'w')); print(shots)
