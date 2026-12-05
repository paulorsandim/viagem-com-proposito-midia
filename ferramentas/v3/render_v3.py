# Proposta de design "clean" para os cortes. Uso: python3 render_v3.py <pasta> <corte> <tag> <saida.mp4>
import json, sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F='/home/claude/fonts/'
def font(n,s): return ImageFont.truetype(F+'Poppins-%s.ttf'%n,s)
W,H=1080,1920; FPS=30
CREAM=(246,243,236); INK=(12,48,46); TEAL=(30,91,87); RED=(163,48,47); SOFT=(122,140,137)
VX,VY,VW,VH,RAD=40,560,1000,750,40
TAG_Y=318; TITLE_Y=378; SUB_C=1422; MAXW=760
K=VH/1080.
GRADE=open('/home/claude/v2/grade.txt').read().strip()
serie,c,TAG,OUT=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
os.chdir(serie); cfg=json.load(open('cuts.json'))[c]; END=cfg['end']
D='/home/claude/v3/tmp_'+c+'/'; os.makedirs(D,exist_ok=True)

# ---------- fundo estático: creme com textura sutil + sombra do vídeo ----------
import numpy as np
yy,xx=np.mgrid[0:H,0:W].astype(float)
t=yy/H
base=np.array([10,40,39.])[None,None,:]*(1-t[...,None])+np.array([22,72,68.])[None,None,:]*t[...,None]
def glow(cx,cy,r,col,a):
    g=np.exp(-(((xx-cx)/r)**2+((yy-cy)/(r*1.3))**2))[...,None]; return g*a*(np.array(col)-base)
base=base+glow(1050,250,620,(40,110,104),0.75)+glow(-80,1700,700,(163,48,47),0.42)+glow(980,1650,520,(234,221,200),0.10)
base+=np.random.uniform(-1.2,1.2,base.shape)
bg=Image.fromarray(np.clip(base,0,255).astype(np.uint8)); d=ImageDraw.Draw(bg)
bg.save(D+'grad.png')
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rounded_rectangle([VX+6,VY+18,VX+VW-6,VY+VH+22],radius=RAD,fill=90)
sh=sh.filter(ImageFilter.GaussianBlur(24))
bg.paste(Image.new('RGB',(W,H),(2,14,13)),(0,0),sh)
dd=ImageDraw.Draw(bg)
# tag da série
ft=font('ExtraBold',30); tw_=dd.textlength(TAG,font=ft)
dd.rounded_rectangle([(W-tw_)/2-24,TAG_Y,(W+tw_)/2+24,TAG_Y+50],radius=25,fill=RED)
dd.text((W/2,TAG_Y+26),TAG,font=ft,fill='white',anchor='mm')
# título
fh=font('Black',66); y=TITLE_Y
for line in cfg['hook']:
    txt=line.capitalize() if False else line
    w=dd.textlength(txt,font=fh); f2=fh if w<=960 else font('Black',int(66*960/w))
    dd.text((W/2,y+38),txt,font=f2,fill='white',anchor='mm'); y+=78
# linha fina de base para a barra de progresso
dd.rounded_rectangle([VX+300,VY+VH+16,VX+VW-300,VY+VH+22],radius=3,fill=(52,92,88))
bg.save(D+'bg.png')
mask=Image.new('L',(VW,VH),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,VW-1,VH-1],radius=RAD,fill=255); mask.save(D+'mask.png')

# ---------- legendas palavra a palavra ----------
fc=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat-Italic[wght].ttf',54); fc.set_variation_by_name('Black Italic'); GAP=16; LH=72
tmp=ImageDraw.Draw(Image.new('L',(10,10)))
def wl(w_): return tmp.textlength(w_,font=fc)
def tw(t): ws=t.split(); return sum(wl(x) for x in ws)+GAP*(len(ws)-1)
def wrap(t):
    lines=[];cur=''
    for w_ in t.split():
        tst=(cur+' '+w_).strip()
        if tw(tst)<=MAXW: cur=tst
        else: lines.append(cur); cur=w_
    lines.append(cur); return lines
chunks=[]
for s,e,t in [(a,b,c_.upper()) for a,b,c_ in cfg['subs']]:
    groups=[];cur=[]
    for w_ in t.split():
        cur.append(w_)
        if len(wrap(' '.join(cur)))>2: cur.pop(); groups.append(cur); cur=[w_]
        elif w_[-1] in '.?!:' and len(' '.join(cur))>18: groups.append(cur); cur=[]
    if cur: groups.append(cur)
    tot=sum(len(' '.join(g)) for g in groups); tt=s
    for g in groups:
        dur=(e-s)*len(' '.join(g))/tot; chunks.append((tt,min(tt+dur,END),' '.join(g))); tt+=dur
words=[]  # (chunk_idx, word_idx, start, end)
for ci,(s,e,t) in enumerate(chunks):
    ws=t.split(); tot=sum(len(x)+1 for x in ws); tt=s
    for wi,x in enumerate(ws):
        du=(e-s)*(len(x)+1)/tot; words.append((ci,wi,tt,tt+du)); tt+=du

def caption_layer(ci,active):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    ls=wrap(chunks[ci][2]); y0=SUB_C-len(ls)*LH//2; k=0
    for j,l in enumerate(ls):
        x=W/2-tw(l)/2; cy=y0+j*LH+LH//2
        for w_ in l.split():
            if k==active:
                d.rounded_rectangle([x-12,cy-38,x+wl(w_)+12,cy+38],radius=12,fill=RED)
                d.text((x,cy),w_,font=fc,fill='white',anchor='lm')
            else:
                d.text((x+3,cy+4),w_,font=fc,fill=(0,0,0,110),anchor='lm')
                d.text((x,cy),w_,font=fc,fill=(255,255,255,255) if k<active else (234,221,200,255),anchor='lm')
            x+=wl(w_)+GAP; k+=1
    return im

# ---------- painéis (destaques e dica) ----------
def panel(lines,tag=None,b0=None):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    top=int(VY+(b0 if b0 is not None else 800)*K)-14
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle([VX,top,VX+VW,VY+VH],radius=RAD,fill=255)
    ImageDraw.Draw(m).rectangle([VX,top,VX+VW,top+RAD],fill=255)
    lay=Image.new('RGBA',(W,H),(9,34,33,255)); im.paste(lay,(0,0),m)
    d.line([(VX,top),(VX+VW,top)],fill=RED+(255,),width=5)
    h=VY+VH-top; n=len(lines)+(1 if tag else 0)
    f1=font('ExtraBold',40); sp=54; yc=top+h/2-(n-1)*sp/2
    if tag:
        f0=font('ExtraBold',30); w0=d.textlength(tag,font=f0)
        d.rounded_rectangle([W/2-w0/2-20,yc-24,W/2+w0/2+20,yc+24],radius=24,fill=RED); d.text((W/2,yc+1),tag,font=f0,fill='white',anchor='mm'); yc+=sp
    for l in lines:
        if d.textlength(l,font=f1)>VW-80: f1=font('ExtraBold',int(40*(VW-80)/d.textlength(l,font=f1)))
        d.text((W/2,yc),l,font=f1,fill=(234,221,200),anchor='mm'); yc+=sp
    return im
panels=[]
B0=cfg.get('band',[800,1080])[0]
for s0,e0,ls in cfg.get('callouts',[]): panels.append((s0,min(e0+0.3,END),panel(ls,None,B0)))
for s0,e0,tag,txt in cfg.get('sq_cards',[]): panels.append((s0,min(e0,END),panel([txt],tag,min(B0,800))))

# ---------- gerar camada de gráficos (RGBA) quadro a quadro ----------
N=int(END*FPS); cache={}
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','%dx%d'%(W,H),'-r',str(FPS),'-i','-',
                    '-c:v','qtrle',D+'top.mov'],stdin=subprocess.PIPE)
for n in range(N):
    t=n/FPS
    cw=None
    for ci,wi,a,b in words:
        if a<=t<b: cw=(ci,wi); break
    if cw is None:
        prev=[w for w in words if w[3]<=t and chunks[w[0]][1]>t]
        if prev: cw=(prev[-1][0],99)
    pi=next((i for i,(a,b,_) in enumerate(panels) if a<=t<b),None)
    key=(cw,pi)
    if key not in cache:
        im=Image.new('RGBA',(W,H),(0,0,0,0))
        if pi is not None: im.alpha_composite(panels[pi][2])
        if cw: im.alpha_composite(caption_layer(*cw))
        cache[key]=im.tobytes()
    fr=Image.frombytes('RGBA',(W,H),cache[key]); pw=int((VW-600)*min(1,t/END))
    if pw>2: ImageDraw.Draw(fr).rounded_rectangle([VX+300,VY+VH+16,VX+300+pw,VY+VH+22],radius=3,fill=RED+(255,))
    p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait()

# ---------- composição ----------
src=cfg.get('src','src_%s.mp4'%c)
shots=json.load(open(c+'.shots.json'))
def cx(v): return max(285,min(480,int(v-720)))
with open(D+'cmds.txt','w') as f:
    for a,e,v,_ in shots: f.write('%.3f crop x %d;\n'%(a,cx(v)))
fl=('[0:v]trim=0:%.2f,setpts=PTS-STARTPTS,sendcmd=f=%scmds.txt,crop=1440:1080:%d:0,scale=%d:%d:flags=lanczos,%s,format=rgba[v];'
    '[3:v]format=gray[m];[v][m]alphamerge[vr];'
    '[1:v]loop=-1:1:0,trim=0:%.2f,setpts=PTS-STARTPTS[bg];[bg][vr]overlay=%d:%d[a];'
    '[a][2:v]overlay=0:0,format=yuv420p[vo];'
    '[0:a]atrim=0:%.2f,asetpts=PTS-STARTPTS,afade=t=out:st=%.2f:d=0.4,loudnorm=I=-14:TP=-1.5:LRA=11[ao]')%(
    END,D,cx(shots[0][2]),VW,VH,GRADE,END,VX,VY,END,END-0.4)
cmd=['ffmpeg','-v','error','-y','-i',src,'-i',D+'bg.png','-i',D+'top.mov','-i',D+'mask.png','-filter_complex',fl,
     '-map','[vo]','-map','[ao]','-r','30','-t','%.2f'%END,'-c:v','libx264','-preset','slow','-crf','12','-c:a','aac','-b:a','256k','-ar','48000',D+'main.mp4']
subprocess.run(cmd,check=True)

# ---------- encerramento clean ----------
card=Image.open(D+'grad.png').convert('RGB'); cd=ImageDraw.Draw(card)
logo=Image.open('/home/claude/pm2/vin_last.png').convert('RGB').crop((412,133,855,567))
lw=420; logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
cw0,ch0=560,logo.height+60
cd.rounded_rectangle([(W-cw0)//2,440,(W+cw0)//2,440+ch0],radius=44,fill=(234,221,200))
card.paste(logo,((W-lw)//2,470))
y=440+ch0+90
f1=font('Black',64)
for t_ in ('ASSISTA AO VÍDEO','COMPLETO'):
    cd.text((W/2,y),t_,font=f1,fill='white',anchor='mm'); y+=80
y+=50; fb=font('ExtraBold',40); bt='LINK NA BIO' if 'ig' in OUT else 'TOQUE NO VÍDEO ABAIXO'; bw=cd.textlength(bt,font=fb)
cd.rounded_rectangle([(W-bw)/2-40,y-38,(W+bw)/2+40,y+38],radius=38,fill=RED); cd.text((W/2,y),bt,font=fb,fill='white',anchor='mm')
card.save(D+'card.png')
dur=END; CL=4.5; XF=0.35
fl=('[1:v]format=yuv420p,setsar=1,fps=30[c];[0:v]setsar=1,fps=30[m];'
    '[m][c]xfade=transition=fade:duration=%.2f:offset=%.3f,format=yuv420p[vo];'
    '[2:a]atrim=0.80,asetpts=PTS-STARTPTS,adelay=%d|%d,volume=1.0[n];'
    '[0:a]apad=pad_dur=%.2f[ma];[ma][n]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[ao]')%(XF,dur-XF,int((dur-XF+0.15)*1000),int((dur-XF+0.15)*1000),CL)
subprocess.run(['ffmpeg','-v','error','-y','-i',D+'main.mp4','-loop','1','-t','%.2f'%(CL+XF),'-i',D+'card.png','-i','/home/claude/pm2/fech.m4a',
                '-filter_complex',fl,'-map','[vo]','-map','[ao]','-t','%.3f'%(dur+CL),'-c:v','libx264','-preset','slow','-crf','17','-profile:v','high',
                '-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',OUT],check=True)
print('ok',OUT)
