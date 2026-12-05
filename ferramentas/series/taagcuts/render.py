import json, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F='/home/claude/fonts/'
def font(n,s): return ImageFont.truetype(F+'Poppins-%s.ttf'%n,s)
W,H=1080,1920; RED=(163,48,47); TEAL=(30,91,87)
c=sys.argv[1]; cfg=json.load(open('cuts.json'))[c]; END=cfg['end']
os.makedirs('ov_'+c,exist_ok=True); D='ov_'+c+'/'
# static frame: top gradient + hook, bottom gradient
fr=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(fr)
for y in range(0,620): d.line([(0,y),(W,y)],fill=(0,0,0,int(150*(1-y/620)**1.4)))
for y in range(1370,H): d.line([(0,y),(W,y)],fill=(8,14,16,int(252*min(1,(y-1370)/110)**1.1)))
fr.save(D+'frame.png'); fr=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(fr)
fh=font('Black',62); y=300
for line in cfg['hook']:
    w=d.textlength(line,font=fh); x0=(W-w)/2
    d.rounded_rectangle([x0-26,y-8,x0+w+26,y+82],radius=18,fill=RED+(255,))
    d.text((W/2,y+37),line,font=fh,fill='white',anchor='mm'); y+=100
fr.save(D+'hook.png')
# captions
fc=font('ExtraBold',56)
GAP=17
def tw(t):
    ws=t.split(); return sum(d.textlength(x,font=fc) for x in ws)+GAP*(len(ws)-1)
def drawline(dd,cx,cy,l):
    x=cx-tw(l)/2
    for w_ in l.split():
        dd.text((x,cy),w_,font=fc,fill='white',anchor='lm',stroke_width=6,stroke_fill='black'); x+=d.textlength(w_,font=fc)+GAP
def wrap(t):
    words=t.split(); lines=[]; cur=''
    for w_ in words:
        tst=(cur+' '+w_).strip()
        if tw(tst)<=900: cur=tst
        else: lines.append(cur); cur=w_
    lines.append(cur); return lines
chunks=[]
for s,e,t in cfg['subs']:
    words=t.split(); groups=[]; cur=[]
    for w_ in words:
        cur.append(w_)
        if len(wrap(' '.join(cur)))>2: cur.pop(); groups.append(cur); cur=[w_]
        elif w_[-1] in '.?!:' and len(' '.join(cur))>18: groups.append(cur); cur=[]
    if cur: groups.append(cur)
    tot=sum(len(' '.join(g)) for g in groups); tt=s
    for g in groups:
        dur=(e-s)*len(' '.join(g))/tot; chunks.append((round(tt,2),round(min(tt+dur,END),2),' '.join(g))); tt+=dur
caps=[]
for i,(s,e,t) in enumerate(chunks):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(im)
    ls=wrap(t); y0=1290-(len(ls)*70)//2
    for j,l in enumerate(ls):
        drawline(dd,W/2,y0+j*72+35,l)
    p=D+'cap%02d.png'%i; im.save(p); caps.append((s,e,p))
# callouts
fco=font('SemiBold',36)
for i,(s0,e0,ls) in enumerate(cfg.get('callouts',[])):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(im)
    ww=max(dd.textlength(l,font=fco) for l in ls); hh=len(ls)*48+24; y0=1435-hh//2
    dd.rounded_rectangle([(W-ww)/2-28,y0,(W+ww)/2+28,y0+hh],radius=16,fill=TEAL+(245,))
    for j,l in enumerate(ls): dd.text((W/2,y0+12+j*48+24),l,font=fco,fill=(234,225,208),anchor='mm')
    p=D+'co%02d.png'%i; im.save(p); caps.append((s0,min(e0,END),p))
# CTA
im=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(im); fct=font('ExtraBold',40); t='VÍDEO COMPLETO NO CANAL'
w=dd.textlength(t,font=fct); dd.rounded_rectangle([(W-w)/2-30,505,(W+w)/2+30,575],radius=16,fill=TEAL+(255,)); dd.text((W/2,541),t,font=fct,fill=(234,225,208),anchor='mm')
im.save(D+'cta.png')
# crop commands
tr=json.load(open(c+'.track.json')); fps=tr['fps']
with open(D+'cmds.txt','w') as f:
    for k,cx in enumerate(tr['cx']):
        f.write('%.2f crop x %d;\n'%(k/fps,int(cx-304)))
x0=int(tr['cx'][0]-304); HU=cfg.get('hook_until',END)
inputs=['-i',cfg.get('base','src_%s.mp4'%c),'-i',D+'frame.png','-i',D+'hook.png']+sum([['-i',p] for _,_,p in caps],[])+['-i',D+'cta.png']
fl=('[0:v]trim=0:%.2f,setpts=PTS-STARTPTS,format=rgba[b0];[b0][1:v]overlay=0:0[v0];[v0][2:v]overlay=0:0:enable=\'lte(t,%.2f)\'[v1]'%(END,HU)) if cfg.get('base') else ('[0:v]trim=0:%.2f,setpts=PTS-STARTPTS,sendcmd=f=%scmds.txt,crop=608:1080:%d:0,scale=1080:1920:flags=lanczos,setsar=1,format=rgba[b0];[b0][1:v]overlay=0:0[v0];[v0][2:v]overlay=0:0:enable=\'lte(t,%.2f)\'[v1]'%(END,D,x0,HU))
last='v1'
for i,(s,e,p) in enumerate(caps):
    fl+=";[%s][%d:v]overlay=0:0:enable='between(t,%.2f,%.2f)'[v%d]"%(last,i+3,s,e-0.03,i+3); last='v%d'%(i+3)
n=len(caps)+3
fl+=";[%s][%d:v]overlay=0:0:enable='gte(t,%.2f)',format=yuv420p[vo]"%(last,n,END-3.2)
fl+=';[0:a]atrim=0:%.2f,asetpts=PTS-STARTPTS,afade=t=out:st=%.2f:d=0.4,loudnorm=I=-14:TP=-1.5:LRA=11[ao]'%(END,END-0.4)
cmd=['ffmpeg','-v','error','-y']+inputs+['-filter_complex',fl,'-map','[vo]','-map','[ao]','-r','30','-c:v','libx264','-preset','medium','-crf','19','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','out_%s.mp4'%c]
subprocess.run(cmd,check=True)
print(c,'ok',len(caps),'captions')
