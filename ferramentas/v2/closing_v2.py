import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F='/home/claude/fonts/'
def font(n,s): return ImageFont.truetype(F+'Poppins-%s.ttf'%n,s)
W,H=1080,1920; RED=(163,48,47); TEAL=(30,91,87); BEI=(234,221,200); DK=(16,44,42)
src,ver,out=sys.argv[1],sys.argv[2],sys.argv[3]   # ver = ig|yt
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]).decode())
tmp='clos_v2_%s/'%os.path.basename(out).replace('.mp4',''); os.makedirs(tmp,exist_ok=True)
subprocess.run(['ffmpeg','-v','error','-y','-sseof','-0.1','-i',src,'-frames:v','1',tmp+'last.png'],check=True)
bgi=Image.open(tmp+'last.png').convert('RGB').filter(ImageFilter.GaussianBlur(28))
bgi=Image.blend(bgi,Image.new('RGB',(W,H),DK),0.55)
d=ImageDraw.Draw(bgi)
# card
cx0,cx1,cy0,cy1=110,970,330,1230
d.rounded_rectangle([cx0,cy0,cx1,cy1],radius=40,fill=BEI)
logo=Image.open('/home/claude/pm2/vin_last.png').convert('RGB').crop((412,133,855,567))  # logo + wordmark on beige
lw=430; logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
bgi.paste(logo,((W-lw)//2,cy0+40))
y=cy0+40+logo.height+40
f1=font('Black',58); t1='ASSISTA O VÍDEO'; t1b='COMPLETO'
for t in (t1,t1b):
    w=d.textlength(t,font=f1); d.rounded_rectangle([(W-w)/2-26,y,(W+w)/2+26,y+86],radius=18,fill=RED)
    d.text((W/2,y+44),t,font=f1,fill='white',anchor='mm'); y+=98
y+=26
f2=font('ExtraBold',46)
if ver=='ig':
    d.text((W/2,y+24),'no YouTube',font=f2,fill=TEAL,anchor='mm')
    d.text((W/2,y+84),'link na bio',font=f2,fill=TEAL,anchor='mm')
else:
    d.text((W/2,y+24),'toque no vídeo',font=f2,fill=TEAL,anchor='mm')
    d.text((W/2,y+84),'relacionado abaixo',font=f2,fill=TEAL,anchor='mm')
# arrow pointing down below card (YT related link sits at bottom)
if ver=='yt':
    ax=W/2; ay=cy1+26
    d.polygon([(ax-46,ay),(ax+46,ay),(ax,ay+52)],fill=BEI)
# narration caption
fc=font('ExtraBold',50)
for j,l in enumerate(['O vídeo completo está no nosso','canal do YouTube. Te esperamos lá!']):
    d.text((W/2,1350+j*66),l,font=fc,fill='white',anchor='mm',stroke_width=5,stroke_fill='black')
bgi.save(tmp+'card_%s.png'%ver)
CL=4.5; XF=0.35
fl=('[1:v]format=yuv420p,setsar=1,fps=30[c];[0:v]setsar=1,fps=30[m];'
    '[m][c]xfade=transition=fade:duration=%.2f:offset=%.3f,format=yuv420p[vo];'
    '[2:a]atrim=0.80,asetpts=PTS-STARTPTS,adelay=%d|%d,volume=1.0[n];'
    '[0:a]apad=pad_dur=%.2f[ma];[ma][n]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[ao]')%(XF,dur-XF,int((dur-XF+0.15)*1000),int((dur-XF+0.15)*1000),CL)
cmd=['ffmpeg','-v','error','-y','-i',src,'-loop','1','-t','%.2f'%(CL+XF),'-i',tmp+'card_%s.png'%ver,'-i','/home/claude/pm2/fech.m4a','-filter_complex',fl,'-map','[vo]','-map','[ao]','-t','%.3f'%(dur+CL),'-c:v','libx264','-preset','slow','-crf','17','-profile:v','high','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',out]
subprocess.run(cmd,check=True); print(out,'ok')
