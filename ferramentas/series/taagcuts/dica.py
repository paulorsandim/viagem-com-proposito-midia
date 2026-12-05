import subprocess, sys, numpy as np
c=sys.argv[1]; dur=float(sys.argv[2])
hits=[]
for t in np.arange(0.25,dur,0.5):
    b=subprocess.run(['ffmpeg','-v','error','-ss','%.2f'%t,'-i','src_%s.mp4'%c,'-frames:v','1','-vf','crop=900:200:1000:30,scale=180:40','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    a=np.frombuffer(b,np.uint8).reshape(-1,3).astype(int)
    red=((abs(a[:,0]-163)<25)&(abs(a[:,1]-48)<25)&(abs(a[:,2]-47)<25)).mean()
    teal=((abs(a[:,0]-30)<22)&(abs(a[:,1]-91)<22)&(abs(a[:,2]-87)<22)).mean()
    if red>0.01 and teal>0.03: hits.append(round(t,2))
print(c,hits)
