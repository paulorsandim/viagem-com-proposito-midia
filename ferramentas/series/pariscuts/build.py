import subprocess, json, sys
CUTS={
 'pc1':[('p1m',9.4,19.3),('p1m',22.95,44.0),('p1b',0.0,13.45),('p1a',44.6,55.95),('p1b',13.6,28.4)],
 'pc2':[('p2a',2.75,7.95),('p2a',14.8,39.3),('p2',16.35,35.75)],
 'pc3':[('p3',17.3,85.0),('p3b',0.0,11.8)],
 'pc5':[('p5',0.0,38.8),('p5',61.2,96.5)],
}
for c in sys.argv[1:]:
    segs=CUTS[c]; ins=[]; fl=''
    for i,(f,a,b) in enumerate(segs):
        ins+=['-i',f+'.mp4']
        fl+='[%d:v]trim=%.3f:%.3f,setpts=PTS-STARTPTS,fps=30,format=yuv420p[v%d];[%d:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st=%.3f:d=0.05[a%d];'%(i,a,b,i,i,a,b,b-a-0.05,i)
    n=len(segs); fl+=''.join('[v%d][a%d]'%(i,i) for i in range(n))+'concat=n=%d:v=1:a=1[v][a]'%n
    subprocess.run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',fl,'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','17','-c:a','aac','-b:a','192k','src_%s.mp4'%c],check=True)
    off=0; marks=[]
    for f,a,b in segs: marks.append(round(off,2)); off+=b-a
    print(c,'dur %.2f'%off,'joins',marks)
