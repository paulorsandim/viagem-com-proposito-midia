import json, sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont
F='/home/claude/fonts/'
def font(n,s): return ImageFont.truetype(F+'Poppins-%s.ttf'%n,s)
W,H=1080,1920; RED=(163,48,47); TEAL=(30,91,87); BEI=(234,225,208); Y0=400
c=sys.argv[1]; cfg=json.load(open('cuts.json'))[c]; END=cfg['end']
D='sq_'+c+'/'; os.makedirs(D,exist_ok=True)
# background canvas
bg=Image.new('RGB',(W,H)); d=ImageDraw.Draw(bg)
for y in range(H):
    t=y/H; d.line([(0,y),(W,y)],fill=(int(16+8*(1-t)),int(44+18*(1-t)),int(42+16*(1-t))))
bg.save(D+'bg.png')
# hook
hk=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(hk); fh=font('Black',64); y=175
for line in cfg['hook']:
    w=d.textlength(line,font=fh); x0=(W-w)/2
    d.rounded_rectangle([x0-26,y-8,x0+w+26,y+84],radius=18,fill=RED+(255,)); d.text((W/2,y+38),line,font=fh,fill='white',anchor='mm'); y+=102
# thin accent line under video
d.rectangle([0,Y0+1080,W,Y0+1086],fill=RED+(255,))
hk.save(D+'hook.png')
fc=font('ExtraBold',54); GAP=16; MAXW=860
def tw(t): ws=t.split(); return sum(d.textlength(x,font=fc) for x in ws)+GAP*(len(ws)-1)
def drawline(dd,cx,cy,l):
    x=cx-tw(l)/2
    for w_ in l.split():
        dd.text((x,cy),w_,font=fc,fill='white',anchor='lm',stroke_width=5,stroke_fill='black'); x+=d.textlength(w_,font=fc)+GAP
def wrap(t):
    lines=[];cur=''
    for w_ in t.split():
        tst=(cur+' '+w_).strip()
        if tw(tst)<=MAXW: cur=tst
        else: lines.append(cur); cur=w_
    lines.append(cur); return lines
chunks=[]
for s,e,t in cfg['subs']:
    groups=[];cur=[]
    for w_ in t.split():
        cur.append(w_)
        if len(wrap(' '.join(cur)))>2: cur.pop(); groups.append(cur); cur=[w_]
        elif w_[-1] in '.?!:' and len(' '.join(cur))>18: groups.append(cur); cur=[]
    if cur: groups.append(cur)
    tot=sum(len(' '.join(g)) for g in groups); tt=s
    for g in groups:
        dur=(e-s)*len(' '.join(g))/tot; chunks.append((tt,min(tt+dur,END),' '.join(g))); tt+=dur
ovs=[]
for i,(s,e,t) in enumerate(chunks):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(im); ls=wrap(t); y0=1572-(len(ls)*68)//2
    for j,l in enumerate(ls): drawline(dd,W/2,y0+j*68+34,l)
    p=D+'cap%02d.png'%i; im.save(p); ovs.append((s,e,p))
fco=font('SemiBold',36)
for i,(s0,e0,ls) in enumerate(cfg.get('callouts',[]) if cfg.get('sq_callouts',False) else []):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(im)
    ww=max(dd.textlength(l,font=fco) for l in ls); hh=len(ls)*48+24; yb=Y0+1080-30-hh
    dd.rounded_rectangle([(W-ww)/2-28,yb,(W+ww)/2+28,yb+hh],radius=16,fill=TEAL+(240,))
    for j,l in enumerate(ls): dd.text((W/2,yb+12+j*48+24),l,font=fco,fill=BEI,anchor='mm')
    p=D+'co%02d.png'%i; im.save(p); ovs.append((s0,min(e0,END),p))
for i,(s0,e0,ls) in enumerate(cfg.get('callouts',[]) if cfg.get('sq_bottom') else []):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(im)
    B0,B1=cfg.get('band',[800,1080]); dd.rectangle([0,Y0+B0,W,Y0+B1],fill=(16,44,42,255))
    f2=font('ExtraBold',44 if B1-B0>200 else 40); n=len(ls); sp=60 if B1-B0>200 else 52; yc=Y0+(B0+B1)//2-(n-1)*sp//2
    for j,l in enumerate(ls): dd.text((W/2,yc+j*sp),l,font=f2,fill=BEI,anchor='mm')
    p=D+'bot%02d.png'%i; im.save(p); ovs.append((s0,min(e0+0.3,END),p))
for i,(s0,e0,tag,txt) in enumerate(cfg.get('sq_cards',[])):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(im)
    YC=Y0+(840 if cfg.get('card_pos')=='bottom' else 0)
    dd.rectangle([0,YC+30,W,YC+210],fill=(16,44,42,255))
    f1=font('ExtraBold',40); w1=dd.textlength(tag,font=f1)
    dd.rounded_rectangle([(W-w1)/2-22,YC+48,(W+w1)/2+22,YC+108],radius=12,fill=RED+(255,)); dd.text((W/2,YC+78),tag,font=f1,fill='white',anchor='mm')
    dd.text((W/2,YC+158),txt,font=font('ExtraBold',44),fill=BEI,anchor='mm')
    p=D+'card%02d.png'%i; im.save(p); ovs.append((s0,min(e0,END),p))
for s0,e0,p in cfg.get('sq_panels',[]): ovs.insert(0,(s0,e0,p))
im=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(im); fct=font('ExtraBold',40); t='VÍDEO COMPLETO NO CANAL'
w=dd.textlength(t,font=fct); dd.rounded_rectangle([(W-w)/2-30,Y0+24,(W+w)/2+30,Y0+94],radius=16,fill=TEAL+(255,)); dd.text((W/2,Y0+60),t,font=fct,fill=BEI,anchor='mm')
im.save(D+'cta.png')
if not os.environ.get('NOCTA'): ovs.append((END-3.2,END,D+'cta.png'))
shots=json.load(open(c+'.shots.json')) if not cfg.get('fixed_crop') else [[0,END,960,0]]
with open(D+'cmds.txt','w') as f:
    for a,e,cx,_ in shots: f.write('%.3f crop x %d;\n'%(a,int(cx-540)))
x0=int(shots[0][2]-540)
inputs=['-i',cfg.get('src','src_%s.mp4'%c),'-loop','1','-i',D+'bg.png','-i',D+'hook.png']+sum([['-i',p] for _,_,p in ovs],[])
FC=cfg.get('fixed_crop'); CROP=('crop=%d:%d:%d:%d,scale=1080:1080'%(FC[2],FC[2],FC[0],FC[1])) if FC else ('sendcmd=f=%scmds.txt,crop=1080:1080:%d:0'%(D,x0))
fl=('[0:v]trim=0:%.2f,setpts=PTS-STARTPTS,'%END)+CROP+(',setsar=1[sq];[1:v]trim=0:%.2f,setpts=PTS-STARTPTS[bgv];[bgv][sq]overlay=0:%d[v0];[v0][2:v]overlay=0:0[v1]'%(END,Y0))
last='v1'
for i,(s,e,p) in enumerate(ovs):
    fl+=";[%s][%d:v]overlay=0:0:enable='between(t,%.2f,%.2f)'[w%d]"%(last,i+3,s,e-0.03,i); last='w%d'%i
fl+=';[%s]format=yuv420p[vo]'%last
fl+=';[0:a]atrim=0:%.2f,asetpts=PTS-STARTPTS,afade=t=out:st=%.2f:d=0.4,loudnorm=I=-14:TP=-1.5:LRA=11[ao]'%(END,END-0.4)
cmd=['ffmpeg','-v','error','-y']+inputs+['-filter_complex',fl,'-map','[vo]','-map','[ao]','-r','30','-t','%.2f'%END,'-c:v','libx264','-preset','medium','-crf','21','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',os.environ.get('OUT','sq_%s.mp4'%c)]
subprocess.run(cmd,check=True); print(c,'ok')
