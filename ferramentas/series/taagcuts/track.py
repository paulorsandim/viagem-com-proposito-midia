import cv2, numpy as np, sys, json, subprocess
src=sys.argv[1]; out=sys.argv[2]
FPS=5; W,H=640,360; S=1920/W
det=cv2.FaceDetectorYN.create('/home/claude/models/yunet.onnx','',(W,H),0.6,0.3,50)
p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf',f'fps={FPS},scale={W}:{H}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
fr=[];i=0;prev=None;cuts=[0]
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    g=cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(64,36)).astype(np.float32)
    if prev is not None and np.abs(g-prev).mean()>40 and i-cuts[-1]>=5: cuts.append(i)
    prev=g
    _,faces=det.detect(f)
    fs=[] if faces is None else [(x*S+w*S/2, w*S, sc) for x,y,w,h,*r,sc in [tuple(fc) for fc in faces]]
    fr.append(fs); i+=1
n=len(fr); cuts.append(n)
tgt=np.full(n,np.nan)
for k,fs in enumerate(fr):
    if not fs: continue
    fs=sorted(fs,key=lambda a:-a[1])
    if len(fs)>=2 and abs(fs[0][0]-fs[1][0])+ (fs[0][1]+fs[1][1])/2 < 600: tgt[k]=(fs[0][0]+fs[1][0])/2
    else: tgt[k]=fs[0][0]
x=np.zeros(n)
for a,b in zip(cuts[:-1],cuts[1:]):
    seg=tgt[a:b]
    if b<=a: continue
    v=seg[~np.isnan(seg)]
    base=np.median(v) if len(v) else 960.0
    s=np.where(np.isnan(seg),np.nan,seg)
    # forward/backward fill
    idx=np.where(~np.isnan(s))[0]
    if len(idx)==0: s[:]=base
    else:
        s=np.interp(np.arange(len(s)),idx,s[idx])
    # smooth: moving average 1.6 s
    k=8; pad=np.pad(s,(k,k),mode='edge'); s=np.convolve(pad,np.ones(2*k+1)/(2*k+1),mode='same')[k:-k]
    x[a:b]=s
x=np.clip(x,304,1616)
json.dump({'fps':FPS,'cx':[round(float(v),1) for v in x],'cuts':cuts},open(out,'w'))
print(n,'frames',len(cuts)-2,'cuts', 'faces in',int((~np.isnan(tgt)).sum()))
