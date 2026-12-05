from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
import numpy as np, os
W,H=1920,1080; F='/home/claude/fonts/'
def font(n,s): return ImageFont.truetype(F+'Poppins-%s.ttf'%n,s)
DTEAL=(12,48,46); RED=(163,48,47); WHITE=(255,255,255); BEGE=(234,221,200)
OUT='/mnt/user-data/outputs/paris-thumb-ab2'; os.makedirs(OUT,exist_ok=True)

def grade(im,c=1.06,col=1.06,b=1.03,sh=70):
    im=ImageEnhance.Contrast(im).enhance(c); im=ImageEnhance.Color(im).enhance(col); im=ImageEnhance.Brightness(im).enhance(b)
    return im.filter(ImageFilter.UnsharpMask(2,sh,2))

def band(canvas,start=700,length=200):
    g=Image.new('L',(W,H),0); gd=ImageDraw.Draw(g)
    for y in range(H): gd.line([(0,y),(W,y)],fill=int(255*min(1,max(0,(y-start)/length))**1.15))
    return Image.composite(Image.new('RGBA',(W,H),DTEAL+(255,)),canvas,g)

def shadow_text(canvas,xy,txt,f,fill=WHITE,anchor='ls',blur=12,op=0.75,off=(8,12)):
    mk=Image.new('L',(W,H),0); ImageDraw.Draw(mk).text(xy,txt,font=f,fill=255,anchor=anchor)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(mk.filter(ImageFilter.GaussianBlur(blur)).point(lambda q:int(q*op)))
    canvas.alpha_composite(sh.transform((W,H),Image.AFFINE,(1,0,-off[0],0,1,-off[1])))
    c=Image.new('RGBA',(W,H),fill+(255,)); c.putalpha(mk); canvas.alpha_composite(c)

def tarja(canvas,x,y,txt,size=60,h=84,fill=RED):
    d=ImageDraw.Draw(canvas); fb=font('ExtraBold',size); bw=d.textlength(txt,font=fb)
    d.rounded_rectangle([x,y,x+bw+56,y+h],radius=14,fill=fill); d.text((x+28,y+h//2+2),txt,font=fb,fill=WHITE,anchor='lm')

# ---------- A: PREÇO ----------
c=Image.open('bE.png').convert('RGB'); c=grade(c,1.03,1.04,1.0,40).convert('RGBA')
c=band(c,690,170)
shadow_text(c,(52,952),'€ 1.047',font('Black',300))
tarja(c,60,975,'PARIS • 4 DIAS • PARA DOIS',58,82)
c.convert('RGB').save(OUT+'/Capa Paris AB2 - A - preco 1047.jpg',quality=92)

# ---------- B: GOLPE ----------
fr=Image.open('gf/g_17.png').convert('RGB').crop((0,470,1080,1440))
fr=fr.resize((int(1080*fr.width/fr.height),1080),Image.LANCZOS); fr=grade(fr,1.08,1.08,1.04,80)
c=Image.new('RGBA',(W,H),DTEAL+(255,))
px=W-fr.width
xx=np.arange(fr.width)[None,:].astype(float)
m=np.clip(xx/170,0,1)**1.3*np.ones((fr.height,1)); c.paste(fr,(px,0),Image.fromarray((m*255).astype(np.uint8)))
# subtle vignette on left panel
c=band(c,760,220)
# listing card
d=ImageDraw.Draw(c); cx,cy,cw,ch=64,70,760,330
card=Image.new('RGBA',(cw+40,ch+40),(0,0,0,0)); ImageDraw.Draw(card).rounded_rectangle([20,20,cw+20,ch+20],radius=26,fill=(0,0,0,150))
c.alpha_composite(card.filter(ImageFilter.GaussianBlur(14)),(cx-14,cy-6))
d.rounded_rectangle([cx,cy,cx+cw,cy+ch],radius=26,fill=WHITE)
d.rounded_rectangle([cx+28,cy+28,cx+218,cy+ch-28],radius=16,fill=(214,222,226))
# little building icon
bx,by=cx+70,cy+92; d.rectangle([bx,by+40,bx+106,by+170],fill=(160,172,180)); d.polygon([(bx-8,by+44),(bx+53,by),(bx+114,by+44)],fill=(160,172,180))
for r in range(3):
    for k in range(3): d.rectangle([bx+14+k*30,by+58+r*36,bx+32+k*30,by+80+r*36],fill=WHITE)
tx=cx+250
d.text((tx,cy+40),'Hotel em Paris',font=font('ExtraBold',50),fill=(30,30,30),anchor='la')
d.text((tx,cy+118),'★★★★★',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',54),fill=(232,170,30),anchor='la')
d.text((tx+300,cy+118),'9,8',font=font('Black',54),fill=(30,30,30),anchor='la')
d.text((tx,cy+196),'3 avaliações',font=font('SemiBold',42),fill=(110,110,110),anchor='la')
d.text((tx,cy+252),'PREÇO MUITO ABAIXO',font=font('ExtraBold',40),fill=(28,140,70),anchor='la')
# stamp
st=Image.new('RGBA',(620,190),(0,0,0,0)); sd=ImageDraw.Draw(st)
sd.rounded_rectangle([8,8,612,182],radius=22,outline=RED+(255,),width=14)
sd.text((310,98),'ERA GOLPE',font=font('Black',112),fill=RED+(255,),anchor='mm')
st=st.rotate(-9,expand=True,resample=Image.BICUBIC)
c.alpha_composite(st,(cx+170,cy+ch-40))
shadow_text(c,(52,952),'PARIS',font('Black',250))
tarja(c,60,975,'O ERRO NA RESERVA DO HOTEL',58,82)
c.convert('RGB').save(OUT+'/Capa Paris AB2 - B - era golpe.jpg',quality=92)

# ---------- C: CASAL A NOITE ----------
fr=Image.open('f_12.png').convert('RGB')
fr=ImageOps.mirror(fr.crop((290,150,1790,993)))
fr=fr.resize((W,H),Image.LANCZOS)
a=np.asarray(fr).astype(float)/255; a=np.power(a,0.82)  # lift shadows
fr=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); fr=grade(fr,1.08,1.12,1.02,60)
c=fr.convert('RGBA'); c=band(c,720,200)
shadow_text(c,(52,952),'PARIS A DOIS',font('Black',196))
tarja(c,60,975,'4 DIAS COM TODOS OS PREÇOS',58,82)
c.convert('RGB').save(OUT+'/Capa Paris AB2 - C - Paris a dois.jpg',quality=92)
print('ok')
