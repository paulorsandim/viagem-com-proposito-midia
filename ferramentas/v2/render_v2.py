# Layout v2 (safe zone) + filtro de filme. Uso: python3 render_v2.py <pasta_da_serie> <corte>
# Gera <pasta>/v2_<corte>.mp4 (sem CTA, alta qualidade) para depois passar no closing_v2.py
import json, sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont
F='/home/claude/fonts/'
def font(n,s): return ImageFont.truetype(F+'Poppins-%s.ttf'%n,s)
W,H=1080,1920; RED=(163,48,47); TEAL=(30,91,87); BEI=(234,225,208); DK=(16,44,42)
# ---- geometria v2 (área segura: y 290 a 1470, texto entre x 180 e 900) ----
HOOK_Y=300; HOOK_STEP=96; VY=510; VH=810; SUB_C=1395; SUB_LH=66; MAXW=720
K=VH/1080.  # escala das coordenadas antigas (vídeo 1080 de altura) para a nova janela
GRADE=open('/home/claude/v2/grade.txt').read().strip()
serie,c=sys.argv[1],sys.argv[2]; os.chdir(serie)
cfg=json.load(open('cuts.json'))[c]; END=cfg['end']
D='v2_'+c+'/'; os.makedirs(D,exist_ok=True)
bg=Image.new('RGB',(W,H)); d=ImageDraw.Draw(bg)
for y in range(H):
    t=y/H; d.line([(0,y),(W,y)],fill=(int(16+8*(1-t)),int(44+18*(1-t)),int(42+16*(1-t))))
bg.save(D+'bg.png')
hk=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(hk); fh=font('Black',60); y=HOOK_Y
for line in cfg['hook']:
    w=d.textlength(line,font=fh)
    if w>900: fh2=font('Black',int(60*900/w)); w=d.textlength(line,font=fh2)
    else: fh2=fh
    x0=(W-w)/2
    d.rounded_rectangle([x0-24,y-6,x0+w+24,y+80],radius=16,fill=RED+(255,)); d.text((W/2,y+36),line,font=fh2,fill='white',anchor='mm'); y+=HOOK_STEP
d.rectangle([0,VY+VH,W,VY+VH+6],fill=RED+(255,))
hk.save(D+'hook.png')
fc=font('ExtraBold',52); GAP=15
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
    im=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(im); ls=wrap(t); y0=SUB_C-(len(ls)*SUB_LH)//2
    for j,l in enumerate(ls): drawline(dd,W/2,y0+j*SUB_LH+SUB_LH//2,l)
    p=D+'cap%02d.png'%i; im.save(p); ovs.append((s,e,p))
# destaques: faixa na parte de baixo do vídeo
for i,(s0,e0,ls) in enumerate(cfg.get('callouts',[]) if cfg.get('sq_bottom') else []):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(im)
    B0,B1=cfg.get('band',[800,1080]); b0=int(VY+B0*K); b1=int(VY+B1*K)
    n=len(ls); f2=font('ExtraBold',42 if b1-b0>150 else 38); sp=56 if b1-b0>150 else 48
    dd.rectangle([0,b0,W,b1],fill=DK+(255,))
    yc=(b0+b1)//2-(n-1)*sp//2
    for j,l in enumerate(ls): dd.text((W/2,yc+j*sp),l,font=f2,fill=BEI,anchor='mm')
    p=D+'bot%02d.png'%i; im.save(p); ovs.append((s0,min(e0+0.3,END),p))
for i,(s0,e0,tag,txt) in enumerate(cfg.get('sq_cards',[])):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(im)
    YC=(VY+VH-200) if cfg.get('card_pos')=='bottom' else VY+10
    dd.rectangle([0,YC,W,YC+180],fill=DK+(255,))
    f1=font('ExtraBold',38); w1=dd.textlength(tag,font=f1)
    dd.rounded_rectangle([(W-w1)/2-22,YC+16,(W+w1)/2+22,YC+74],radius=12,fill=RED+(255,)); dd.text((W/2,YC+45),tag,font=f1,fill='white',anchor='mm')
    f3=font('ExtraBold',42)
    if dd.textlength(txt,font=f3)>980: f3=font('ExtraBold',int(42*980/dd.textlength(txt,font=f3)))
    dd.text((W/2,YC+128),txt,font=f3,fill=BEI,anchor='mm')
    p=D+'card%02d.png'%i; im.save(p); ovs.append((s0,min(e0,END),p))
src=cfg.get('src','src_%s.mp4'%c)
sw=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width','-of','csv=p=0',src]).decode().strip())
FC=cfg.get('fixed_crop')
if FC:
    x,y,s=FC; h=int(round(s*3/4/2))*2
    yy=y+(s-h)//2 if sw==1080 else y+s-h
    CROP='crop=%d:%d:%d:%d,scale=1080:810:flags=lanczos'%(s,h,x,yy)
else:
    shots=json.load(open(c+'.shots.json'))
    def cx(v): return max(285,min(480,int(v-720)))
    with open(D+'cmds.txt','w') as f:
        for a,e,v,_ in shots: f.write('%.3f crop x %d;\n'%(a,cx(v)))
    CROP='sendcmd=f=%scmds.txt,crop=1440:1080:%d:0,scale=1080:810:flags=lanczos'%(D,cx(shots[0][2]))
inputs=['-i',src,'-loop','1','-i',D+'bg.png','-i',D+'hook.png']+sum([['-i',p] for _,_,p in ovs],[])
fl=('[0:v]trim=0:%.2f,setpts=PTS-STARTPTS,'%END)+CROP+','+GRADE+(',setsar=1[sq];[1:v]trim=0:%.2f,setpts=PTS-STARTPTS[bgv];[bgv][sq]overlay=0:%d[v0];[v0][2:v]overlay=0:0[v1]'%(END,VY))
last='v1'
for i,(s,e,p) in enumerate(ovs):
    fl+=";[%s][%d:v]overlay=0:0:enable='between(t,%.2f,%.2f)'[w%d]"%(last,i+3,s,e-0.03,i); last='w%d'%i
fl+=';[%s]format=yuv420p[vo]'%last
fl+=';[0:a]atrim=0:%.2f,asetpts=PTS-STARTPTS,afade=t=out:st=%.2f:d=0.4,loudnorm=I=-14:TP=-1.5:LRA=11[ao]'%(END,END-0.4)
cmd=['ffmpeg','-v','error','-y']+inputs+['-filter_complex',fl,'-map','[vo]','-map','[ao]','-r','30','-t','%.2f'%END,
     '-c:v','libx264','-preset','slow','-crf','12','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','v2_%s.mp4'%c]
subprocess.run(cmd,check=True); print(c,'ok')
