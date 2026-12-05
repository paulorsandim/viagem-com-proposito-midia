import subprocess, sys
def seg(src,s,e,out,mode):
    if mode=='raw': vf='scale=1920:1080,fps=30,setsar=1'
    elif mode=='fit': vf='scale=1080:608,pad=1080:1080:0:236:color=0x0E3432,fps=30,setsar=1'
    elif mode.startswith('crop'): x=int(mode[4:]); vf='crop=1080:1080:%d:0,fps=30,setsar=1'%x
    subprocess.run(['ffmpeg','-v','error','-y','-ss','%.3f'%s,'-i',src,'-t','%.3f'%(e-s),'-vf',vf,'-af','aresample=48000,afade=t=in:d=0.04,afade=t=out:st=%.3f:d=0.06'%(e-s-0.06),'-c:v','libx264','-preset','veryfast','-crf','16','-c:a','pcm_s16le','-ac','2',out],check=True)
CUTS={
 'pm2':[('r2.mp4',109.15,137.95,'raw'),('r2.mp4',14.75,36.95,'raw'),('r2.mp4',58.0,79.98,'raw')],
 'pm3':[('r3.mp4',52.62,88.98,'raw'),('r3.mp4',26.75,40.62,'raw'),('r3.mp4',1.30,6.22,'raw')],
 'pm4':[('r5.mp4',25.15,32.80,'raw'),('r5.mp4',5.10,25.20,'raw'),('r5.mp4',47.05,54.85,'raw')],
 'ok3':[('o_a.mp4',1.0,7.85,'fit'),('o_a.mp4',7.85,17.40,'crop40'),('o_b.mp4',12.65,39.40,'fit')],
}
for c in sys.argv[1:]:
    parts=[]
    for i,(src,s,e,m) in enumerate(CUTS[c]):
        o='seg_%s_%d.mkv'%(c,i); seg(src,s,e,o,m); parts.append(o)
    open('l_%s.txt'%c,'w').write(''.join("file '%s'\n"%p for p in parts))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','l_%s.txt'%c,'-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-b:a','192k','src_%s.mp4'%c],check=True)
    print(c, subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','src_%s.mp4'%c]).decode().strip())
