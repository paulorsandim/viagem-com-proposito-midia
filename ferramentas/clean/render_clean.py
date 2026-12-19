# Layout clean dos cortes (regra 08, 17/12/2026). Uso: python3 render_clean.py <cfg.json> [ig|yt]
# cfg: {name, long, segs:[[c0,c1,l0]...], end, hook:[...], subs:[[s,e,t]...], labels:[[s,e,tag|null,[linhas]]...],
#       pill, flag(fr|it|null), dest, dest_sub, crops:{"<shot_idx>": x_centro}, grade:true}
import json, sys, subprocess, os, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
G='/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'
FONTDIR='/home/claude/viagem-com-proposito-midia/ferramentas/fonts/Poppins-%s.ttf'
def font(n,s):
    return ImageFont.truetype(FONTDIR%n if os.path.exists(FONTDIR%n) else G%n,s)
W,H=1080,1920; RED=(163,48,47); DARK=(26,26,26)
GRADE=open('/home/claude/viagem-com-proposito-midia/ferramentas/v2/grade.txt').read().strip()
FECH='/home/claude/viagem-com-proposito-midia/ferramentas/v2/fech.m4a'
CASC=cv2.CascadeClassifier('/home/claude/work/whl4/cv2/data/haarcascade_frontalface_default.xml')
cfg=json.load(open(sys.argv[1])); VER=sys.argv[2] if len(sys.argv)>2 else 'ig'
D=os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])),cfg['name'])+'/'; os.makedirs(D,exist_ok=True)
END=cfg['end']
def run(c): subprocess.run(c,check=True)

# ---------- 1. fonte em 1920x1080 a partir do vídeo longo ----------
src=D+'src.mkv'
if not os.path.exists(src):
    SP=cfg.get('speed',1.0); ins=['-i',cfg['audio']];fl=''
    for i,(c0,c1,l0) in enumerate(cfg['segs']):
        d=(c1-c0)*SP; ins+=['-ss','%.3f'%max(l0-1,0),'-t','%.3f'%(d+2),'-i',cfg['long']]; pre=min(1,l0)
        fl+='[%d:v]trim=%.4f:%.4f,setpts=(PTS-STARTPTS)/%.4f,fps=30,scale=1920:1080,setsar=1,format=yuv420p[v%d];'%(i+1,pre,pre+d,SP,i)
    n=len(cfg['segs']); fl+=''.join('[v%d]'%i for i in range(n))+'concat=n=%d:v=1:a=0[v];[0:a]atrim=0:%.3f,asetpts=PTS-STARTPTS,aresample=48000[a]'%(n,END)
    run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',fl,'-map','[v]','-map','[a]','-t','%.3f'%END,'-c:v','libx264','-preset','veryfast','-crf','12','-c:a','pcm_s16le',D+'tmp_src.mkv'])
    os.rename(D+'tmp_src.mkv',src)

# ---------- 2. planos (troca de cena) ----------
cuts=[0.0]
out=subprocess.run(['ffmpeg','-i',src,'-vf',"select='gt(scene,0.30)',showinfo",'-an','-f','null','-'],capture_output=True,text=True).stderr
for l in out.splitlines():
    if 'pts_time:' in l:
        t=float(l.split('pts_time:')[1].split()[0])
        if t-cuts[-1]>0.6: cuts.append(t)
for c0,c1,l0 in cfg['segs'][1:]:
    if all(abs(c0-x)>0.4 for x in cuts): cuts.append(c0)
cuts=sorted(cuts)+[END]
shots=[(cuts[i],cuts[i+1]) for i in range(len(cuts)-1) if cuts[i+1]-cuts[i]>0.05]

# ---------- 3. enquadramento 9:16 (608x1080): rosto de quem fala ----------
CW=608; XMIN=cfg.get('xmin',0); XMAX=cfg.get('xmax',1920-CW)
cap=cv2.VideoCapture(src)
def faces_at(t):
    cap.set(cv2.CAP_PROP_POS_MSEC,t*1000); ok,fr=cap.read()
    if not ok: return []
    g=cv2.cvtColor(cv2.resize(fr,(960,540)),cv2.COLOR_BGR2GRAY)
    fs=CASC.detectMultiScale(g,1.1,6,minSize=(50,50))
    return [(x*2+w,w*2,y*2+h) for x,y,w,h in fs]
# voz: masculina (Paulo) ou feminina (Fernanda) por legenda, pela frequência fundamental
aud=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',src,'-ac','1','-ar','16000','-f','s16le','-']),np.int16).astype(np.float32)
def f0(s,e):
    x=aud[int(s*16000):int(e*16000)]; fr=640; vals=[]
    for i in range(0,len(x)-fr,320):
        w=x[i:i+fr]-x[i:i+fr].mean()
        if np.sqrt((w**2).mean())<300: continue
        r=np.correlate(w,w,'full')[fr-1:]; lo,hi=16000//350,16000//70
        k=lo+int(np.argmax(r[lo:hi]))
        if r[k]>0.4*r[0]: vals.append(16000/k)
    return float(np.median(vals)) if len(vals)>5 else None
spk=[]
for s_,e_,t_ in cfg['subs']:
    p=f0(s_,e_); spk.append((s_,e_,None if p is None else ('F' if p>165 else 'M')))
SIDE=cfg.get('side',{'M':'left','F':'right'})
def who(t):
    for s_,e_,g in spk:
        if s_-0.3<=t<=e_+0.3: return g
    return None
ov=cfg.get('crops',{}); plan=[]   # (inicio, fim, x)
def clampx(c): return int(min(max(c-CW/2,XMIN),XMAX))
prev=960
for i,(a,b) in enumerate(shots):
    hit=[x_ for t_,x_ in cfg.get('crop_at',[]) if a<=t_<b]
    if str(i) in ov or hit:
        xc=hit[0] if hit else ov[str(i)]
        plan.append((a,b,clampx(xc))); prev=xc; continue
    samp=[(t,faces_at(t)) for t in np.linspace(a+0.1,b-0.1,max(4,int((b-a)/1.0)))]
    samp=[(t,sorted(fs,key=lambda z:-z[1])[:2]) for t,fs in samp]
    allf=[f for _,fs in samp for f in fs]
    if not allf: plan.append((a,b,clampx(prev))); continue
    xsF=sorted(f[0] for f in allf)
    pairs=[fs for _,fs in samp if len(fs)==2 and abs(fs[0][0]-fs[1][0])>300]
    two = len(pairs)>=max(1,len(samp)*0.3)
    if not two:
        c=float(np.median([fs[0][0] for _,fs in samp if fs])); plan.append((a,b,clampx(c))); prev=c; continue
    L_=float(np.median([min(p[0][0],p[1][0]) for p in pairs])); R_=float(np.median([max(p[0][0],p[1][0]) for p in pairs]))
    # troca seca nas fronteiras das legendas, trechos de no mínimo 1,5 s
    pts=[a]; side=[]
    cur=None; t=a
    marks=sorted(set([a]+[x for s_,e_,g in spk for x in (s_,) if a<s_<b]))
    segs_=[]
    for j,m in enumerate(marks):
        m2=marks[j+1] if j+1<len(marks) else b
        g=who((m+m2)/2) or who(m+0.2); sd=SIDE.get(g) if g else None
        segs_.append([m,m2,sd])
    for sg in segs_:
        if sg[2] is None: sg[2]=cur or 'left'
        cur=sg[2]
    merged=[]
    for sg in segs_:
        if merged and (merged[-1][2]==sg[2] or sg[1]-sg[0]<1.5): merged[-1][1]=sg[1]
        else: merged.append(sg)
    for m,m2,sd in merged:
        c=L_ if sd=='left' else R_; plan.append((m,m2,clampx(c))); prev=c
shots=[(p[0],p[1]) for p in plan]; xs=[p[2] for p in plan]
for r0,r1,xc in cfg.get('crop_ranges',[]):
    np_=[]
    for a,b,x in zip([p[0] for p in shots],[p[1] for p in shots],xs):
        if b<=r0 or a>=r1: np_.append((a,b,x)); continue
        if a<r0: np_.append((a,r0,x))
        np_.append((max(a,r0),min(b,r1),clampx(xc)))
        if b>r1: np_.append((r1,b,x))
    shots=[(a,b) for a,b,_ in np_]; xs=[x for _,_,x in np_]
json.dump({'shots':shots,'x':xs,'spk':spk},open(D+'shots.json','w'),indent=0)

# ---------- 4. camadas gráficas ----------
def shadow():
    a=np.zeros((H,W),np.float32)
    for y in range(0,620): a[y]=0.60*(1-y/620)**1.2
    for y in range(1050,H): a[y]=0.60*((y-1050)/(H-1050))**1.1
    im=np.zeros((H,W,4),np.uint8); im[...,3]=(a*255).astype(np.uint8); return Image.fromarray(im,'RGBA')
def flag(d,x,y,k,h=26):
    w=int(h*1.5)
    cols={'fr':[(0,35,149),(255,255,255),(237,41,57)],'it':[(0,146,70),(255,255,255),(206,43,55)]}.get(k)
    if not cols: return 0
    for j,c in enumerate(cols): d.rectangle([x+j*w/3,y,x+(j+1)*w/3,y+h],fill=c)
    return w
def pill(im,y=290):
    d=ImageDraw.Draw(im); f=font('SemiBold',34); t=cfg['pill']
    tw=d.textlength(t,font=f); fw=39 if cfg.get('flag') else 0
    x0=60; w=22+44+14+tw+(18+fw if fw else 0)+24; h=62
    d.rounded_rectangle([x0,y,x0+w,y+h],radius=31,fill=(255,255,255,255))
    px=x0+22; d.rounded_rectangle([px,y+17,px+44,y+45],radius=8,fill=RED); d.polygon([(px+17,y+23),(px+17,y+39),(px+30,y+31)],fill='white')
    d.text((px+58,y+h/2),t,font=f,fill=DARK,anchor='lm')
    if fw: flag(d,px+58+tw+18,y+18,cfg['flag'])
def text_shadow(base,draw_fn,blur=6,alpha=150):
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); draw_fn(ImageDraw.Draw(sh),(0,0,0,alpha)); sh=sh.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(sh); draw_fn(ImageDraw.Draw(base),None)
def wrapw(d,words,f,maxw):
    lines=[];cur=''
    for w_ in words:
        t=(cur+' '+w_).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: lines.append(cur); cur=w_
    lines.append(cur); return lines
top=Image.new('RGBA',(W,H),(0,0,0,0)); top.alpha_composite(shadow()); pill(top)
dd=ImageDraw.Draw(top); words=' '.join(cfg['hook']).split()
fs=78
while True:
    fh=font('ExtraBold',fs); tl=wrapw(dd,words,fh,960)
    if len(tl)<=2: break
    fs-=4
LH=int(fs*1.08)
def dhook(d,col):
    for j,l in enumerate(tl): d.text((60+(3 if col else 0),400+j*LH+(4 if col else 0)),l,font=fh,fill=col or 'white')
text_shadow(top,dhook)
TITLE_END=400+len(tl)*LH
top.save(D+'top.png')
ovs=[]
# legendas
fc=font('ExtraBold',54); GAP=14; LHs=66
md=ImageDraw.Draw(Image.new('RGB',(10,10)))
def tw(t): return sum(md.textlength(x,font=fc) for x in t.split())+GAP*(len(t.split())-1)
def wrap(t):
    lines=[];cur=''
    for w_ in t.split():
        s=(cur+' '+w_).strip()
        if tw(s)<=900: cur=s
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
        du=(e-s)*len(' '.join(g))/tot; chunks.append((tt,min(tt+du,END),' '.join(g))); tt+=du
for i,(s,e,t) in enumerate(chunks):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); ls=wrap(t); y0=1380-(len(ls)*LHs)//2
    for j,l in enumerate(ls):
        x=W/2-tw(l)/2; cy=y0+j*LHs+LHs//2
        for w_ in l.split():
            d.text((x,cy),w_,font=fc,fill='white',anchor='lm',stroke_width=5,stroke_fill='black'); x+=md.textlength(w_,font=fc)+GAP
    p=D+'cap%02d.png'%i; im.save(p); ovs.append((s,e,p))
# rótulos de informação (substituem as faixas verdes): etiqueta vermelha + caixa branca, abaixo do título
for i,(s,e,tag,lines) in enumerate(cfg.get('labels',[])):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); y=TITLE_END+34; x0=60
    if tag:
        ft=font('Bold',30); w=d.textlength(tag,font=ft)
        d.rounded_rectangle([x0,y,x0+w+36,y+50],radius=10,fill=RED); d.text((x0+18,y+25),tag,font=ft,fill='white',anchor='lm'); y+=62
    fl_=font('SemiBold',38); mw=max(d.textlength(l,font=fl_) for l in lines)
    if mw>900: fl_=font('SemiBold',int(38*900/mw)); mw=max(d.textlength(l,font=fl_) for l in lines)
    lh=int(fl_.size*1.32); hb=len(lines)*lh+28
    d.rounded_rectangle([x0,y,x0+mw+44,y+hb],radius=16,fill=(255,255,255,240))
    for j,l in enumerate(lines): d.text((x0+22,y+14+j*lh+lh/2),l,font=fl_,fill=DARK,anchor='lm')
    p=D+'lab%02d.png'%i; im.save(p); ovs.append((s,min(e,END),p))

# ---------- 5. vídeo: recorte por plano + cor + camadas ----------
parts=[]
def needs_shrink(a,b,x):
    tops=[]
    for t in np.linspace(a+0.1,max(a+0.1,b-0.1),3):
        fs=[f for f in faces_at(t) if x<=f[0]<=x+CW]
        if fs: tops.append(max(fs,key=lambda z:z[1])[2])
    return bool(tops) and bool(np.median(tops)*1920/1080 < 640)
shr=[any(a<=t_<b for t_ in cfg.get('shrink_at',[])) or ((not cfg.get('no_shrink')) and needs_shrink(a,b,x)) for (a,b),x in zip(shots,xs)]
json.dump({'shots':shots,'x':xs,'shrink':shr,'spk':spk},open(D+'shots.json','w'),indent=0)
for i,((a,b),x) in enumerate(zip(shots,xs)):
    o=D+'sh%03d.mkv'%i
    WM=cfg.get('wm')
    pre_=('split[w1][w2];[w2]crop=%d:%d:%d:%d,boxblur=20:4[wb];[w1][wb]overlay=%d:%d,'%(WM[2]-WM[0],WM[3]-WM[1],WM[0],WM[1],WM[0],WM[1]) if WM and ((x<WM[2] and x+CW>WM[0]) or cfg.get('mode')=='fit') else '')
    if cfg.get('mode')=='fit':
        FY=cfg.get('fit_y',640)
        vf=pre_+'split[s1][s2];[s1]crop=608:1080:656:0,scale=1080:1920,boxblur=30:3[sb];[s2]scale=1080:608:flags=lanczos[sf];[sb][sf]overlay=0:%d,setsar=1'%FY+(','+GRADE if cfg.get('grade',True) else '')
    elif shr[i]:
        vf=pre_+'crop=%d:1080:%d:0,split[s1][s2];[s1]scale=1080:1920,boxblur=30:3[sb];[s2]scale=864:1536:flags=lanczos[sf];[sb][sf]overlay=108:384,setsar=1'%(CW,x)+(','+GRADE if cfg.get('grade',True) else '')
    else:
        vf=pre_+'crop=%d:1080:%d:0,scale=1080:1920:flags=lanczos,setsar=1'%(CW,x)+(','+GRADE if cfg.get('grade',True) else '')
    run(['ffmpeg','-v','error','-y','-ss','%.4f'%a,'-i',src,'-t','%.4f'%(b-a),'-vf',vf,'-an','-c:v','libx264','-preset','veryfast','-crf','12','-r','30',o]); parts.append(o)
open(D+'parts.txt','w').write(''.join("file '%s'\n"%p for p in parts))
run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'parts.txt','-c','copy',D+'vid.mkv'])
ins=['-i',D+'vid.mkv','-i',src,'-i',D+'top.png']
BL=cfg.get('blur',[])   # [[s,e,y0,y1],...]
fl='[0:v]null[bz0]'
for k,(s0,e0,y0,y1) in enumerate(BL):
    fl+=';[bz%d]split[bq%d][br%d];[br%d]crop=1080:%d:0:%d,boxblur=28:3[bb%d];[bq%d][bb%d]overlay=0:%d:enable=\'between(t,%.3f,%.3f)\'[bz%d]'%(k,k,k,k,y1-y0,y0,k,k,k,y0,s0,e0,k+1)
fl+=';[bz%d][2:v]overlay=0:0[b0]'%len(BL); last='b0'
for k,(s,e,p) in enumerate(ovs):
    ins+=['-i',p]; fl+=';[%s][%d:v]overlay=0:0:enable=\'between(t,%.3f,%.3f)\'[b%d]'%(last,k+3,s,e,k+1); last='b%d'%(k+1)
fl+=';[%s]tpad=stop_mode=clone:stop_duration=1,trim=0:%.3f,setpts=PTS-STARTPTS,format=yuv420p[vo]'%(last,END)
fl+=';[1:a]atrim=0:%.3f,asetpts=PTS-STARTPTS,afade=t=out:st=%.3f:d=0.3,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ao]'%(END,END-0.3)
body=D+'body.mp4'
run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',fl,'-map','[vo]','-map','[ao]','-c:v','libx264','-preset','medium','-crf','14','-c:a','aac','-b:a','256k',body])

# ---------- 6. card final (4,5 s) ----------
run(['ffmpeg','-v','error','-y','-sseof','-0.3','-i',body,'-frames:v','1',D+'last.png'])
bg=Image.open(D+'last.png').convert('RGB').filter(ImageFilter.GaussianBlur(18)).convert('RGBA')
bg.alpha_composite(shadow()); sh=Image.new('RGBA',(W,H),(0,0,0,70)); bg.alpha_composite(sh); pill(bg)
d=ImageDraw.Draw(bg)
fdest=font('ExtraBold',176)
while d.textlength(cfg['dest'],font=fdest)>960: fdest=font('ExtraBold',fdest.size-8)
def ddest(dr,col):
    o=(4,5) if col else (0,0)
    dr.text((60+o[0],1010+o[1]),cfg['dest'],font=fdest,fill=col or 'white',anchor='ls')
text_shadow(bg,ddest,8,160)
fsub=font('SemiBold',62); sp=8
def spaced(dr,x,y,t,f,fill):
    for ch in t: dr.text((x,y),ch,font=f,fill=fill,anchor='ls'); x+=dr.textlength(ch,font=f)+sp
    return x
while sum(d.textlength(c,font=fsub)+sp for c in cfg['dest_sub'])>960: fsub=font('SemiBold',fsub.size-4)
def dsub(dr,col): spaced(dr,62+(3 if col else 0),1092+(3 if col else 0),cfg['dest_sub'],fsub,col or 'white')
text_shadow(bg,dsub,5,150)
fm=font('Medium',36); d.text((62,1160),'O vídeo completo está no nosso canal.',font=fm,fill='white',anchor='ls',stroke_width=1,stroke_fill=(0,0,0))
by=1190; fb=font('SemiBold',38); bt='Assista no YouTube'; bw=d.textlength(bt,font=fb)+24+44+18+28
d.rounded_rectangle([60,by,60+bw,by+76],radius=12,fill='white')
px=84; d.rounded_rectangle([px,by+22,px+44,by+54],radius=8,fill=RED); d.polygon([(px+17,by+29),(px+17,by+47),(px+31,by+38)],fill='white')
d.text((px+62,by+38),bt,font=fb,fill=DARK,anchor='lm')
d.text((60+bw+26,by+38),'Link na bio' if VER=='ig' else 'Vídeo relacionado acima',font=font('Medium',30),fill='white',anchor='lm')
# legenda da locução de fechamento
fc2=font('ExtraBold',50)
for j,l in enumerate(['O vídeo completo está no nosso','canal do YouTube. Te esperamos lá!']):
    d.text((W/2,1380-33+j*66),l,font=fc2,fill='white',anchor='mm',stroke_width=5,stroke_fill='black')
bg.convert('RGB').save(D+'card_%s.png'%VER)
CL=4.5; XF=0.35
fl=('[1:v]format=yuv420p,setsar=1,fps=30[c];[0:v]setsar=1,fps=30[m];[m][c]xfade=transition=fade:duration=%.2f:offset=%.3f,format=yuv420p[vo];'
    '[2:a]atrim=0.80,asetpts=PTS-STARTPTS,adelay=%d|%d[n];[0:a]apad=pad_dur=%.2f[ma];[ma][n]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[ao]')%(XF,END-XF,int((END-XF+0.15)*1000),int((END-XF+0.15)*1000),CL)
out=D+'%s-clean-%s.mp4'%(cfg['name'],VER)
run(['ffmpeg','-v','error','-y','-i',body,'-loop','1','-t','%.2f'%(CL+XF),'-i',D+'card_%s.png'%VER,'-i',FECH,'-filter_complex',fl,'-map','[vo]','-map','[ao]','-t','%.3f'%(END+CL),
     '-c:v','libx264','-preset','slow','-crf','17','-profile:v','high','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',out])
print(out)
