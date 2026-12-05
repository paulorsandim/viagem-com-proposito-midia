from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps, ImageChops
import numpy as np, sys
W,H=1920,1080; F='/home/claude/fonts/'
def font(n,s): return ImageFont.truetype(F+'Poppins-%s.ttf'%n,s)
DTEAL=(12,48,46); RED=(163,48,47); WHITE=(255,255,255)
foto=sys.argv[1]; BL=int(sys.argv[2]) if len(sys.argv)>2 else 150
SC=1.3; TW=330
def grade(im,c=1.05,col=1.06,b=1.03,sh=80):
    im=ImageEnhance.Contrast(im).enhance(c); im=ImageEnhance.Color(im).enhance(col); im=ImageEnhance.Brightness(im).enhance(b)
    return im.filter(ImageFilter.UnsharpMask(2,sh,2))
S=330; f=font('Black',S); X=60; BASE=968
tmp=ImageDraw.Draw(Image.new('L',(10,10))); wP=tmp.textlength('P',font=f); gap=10
# right photo first (to sample sky)
import os
p=Image.open('nf%s_o.png'%foto).convert('RGB'); k=p.width/900
if os.environ.get('CROPY'):
    y0=int(os.environ['CROPY']); sc=float(os.environ['SCALE'])
    p=p.crop((0,y0,p.width,p.height)); p=p.resize((int(p.width*sc),int(p.height*sc)),Image.LANCZOS)
    if p.height<H:
        q=Image.new('RGB',(p.width,H)); q.paste(p,(0,0)); q.paste(p.crop((0,p.height-2,p.width,p.height)).resize((p.width,H-p.height)),(0,p.height)); p=q
    else: p=p.crop((0,0,p.width,H))
else:
    p=p.crop((0,int(540*k),p.width,int(1600*k))); sc=H/p.height; p=p.resize((int(p.width*sc),H),Image.LANCZOS)
pa=np.asarray(p).astype(float)
edge=[pa[y,0:30].mean(0) for y in range(H)]
# sky rows: use photo edge colors where it is sky (top rows until first bright/dark break), then warm continuation
ys_sky=int(sys.argv[3]) if len(sys.argv)>3 else 250
top=np.array(edge[0]); hor=np.array(edge[ys_sky])
low=np.array([246,196,140.])
col=np.zeros((H,3))
for y in range(H):
    if y<=ys_sky: col[y]=edge[y]
    else:
        t=min(1,(y-ys_sky)/450); col[y]=hor*(1-t)+low*t
# smooth vertically
k=np.ones(41)/41
for c in range(3): col[:,c]=np.convolve(np.pad(col[:,c],20,mode='edge'),k,mode='valid')
sky=np.zeros((H,W,3))
xs=np.linspace(0,1,W)[None,:,None]
cool=np.array([196,212,228.])  # slightly bluer far left, upper part
wy=np.clip(1-np.arange(H)/700,0,1)[:,None,None]
sky=col[:,None,:]*(1-0.35*(1-xs)*wy)+cool[None,None,:]*(0.35*(1-xs)*wy)
# warm glow near seam at horizon
gx=np.exp(-((np.arange(W)-1050)/520.)**2)[None,:]; gy=np.exp(-((np.arange(H)-560)/260.)**2)[:,None]
sky+= (np.array([30,12,-18.])[None,None,:])*(gx*gy)[...,None]
sky+=np.random.normal(0,1.2,sky.shape)
canvas=Image.fromarray(np.clip(sky,0,255).astype(np.uint8))
# photo with soft left edge
YH=int(sys.argv[6]) if len(sys.argv)>6 else 0
BW=int(sys.argv[7]) if len(sys.argv)>7 else BL
xx=np.arange(p.width)[None,:].astype(float); yy=np.arange(p.height)[:,None].astype(float)
wrow=np.where(yy<YH-60,BW,np.where(yy>YH,BL,BW+(BL-BW)*(yy-(YH-60))/60))
mm=np.clip(xx/wrow,0,1)**1.3
m=Image.fromarray((mm*255).astype(np.uint8))
canvas.paste(p,(W-p.width,0),m)
if len(sys.argv)>8 and sys.argv[8]=='people':
    from rembg import remove, new_session
    pm=remove(p,session=new_session('isnet-general-use'),only_mask=True)
    pm=pm.filter(ImageFilter.GaussianBlur(1.5))
    ramp=np.clip(np.arange(p.width)/160.,0,1)[None,:]**1.2
    pm=Image.fromarray((np.asarray(pm).astype(float)*ramp).astype(np.uint8))
    # only keep people mask where the photo is partially transparent (inside blend zone)
    canvas.paste(p,(W-p.width,0),pm)
    if os.environ.get('BASEONLY'):
        fm=Image.new('L',(W,H),0); fm.paste(pm,(W-p.width,0)); fm.save('pmask.png')
canvas=grade(canvas.convert('RGB')).convert('RGBA')
g=Image.new('L',(W,H),0); gd=ImageDraw.Draw(g)
for y in range(H): gd.line([(0,y),(W,y)],fill=int(255*min(1,max(0,(y-700)/180))**1.15))
# tower cutout (real tower from footage) as background element, like the v3 reference
TS=float(sys.argv[4]) if len(sys.argv)>4 else 1.12
ci=Image.open('tcut_tor_1714.2.png'); ci=ci.resize((int(ci.width*TS),int(ci.height*TS)),Image.LANCZOS)
src=Image.open('tor_1714.2.png').convert('RGB').resize((int(1920*TS),int(1080*TS)),Image.LANCZOS)
CO=int(450*TS); RB=int(840*TS)
cut=np.asarray(ci)[...,3]
ys,xs_=np.where(cut[:RB]>128); top=ys.min(); cxs=(xs_.min()+xs_.max())/2
TX=int(sys.argv[5]) if len(sys.argv)>5 else 470
offx=int(TX-(cxs+CO)); offy=12-top+int(os.environ.get('TY','0'))
tsrc=src.crop((CO,0,CO+cut.shape[1],RB)).convert('RGB')
tsrc=ImageEnhance.Contrast(tsrc).enhance(1.12); tsrc=ImageEnhance.Brightness(tsrc).enhance(0.97)
ta=np.clip((cut[:RB].astype(float)-60)*1.6,0,255).astype(np.uint8)
t2=tsrc.convert('RGBA'); t2.putalpha(Image.fromarray(ta))
tl=Image.new('RGBA',(W,H),(0,0,0,0)); tl.alpha_composite(t2,(CO+offx,offy))
canvas.alpha_composite(tl)
if os.environ.get('BASEONLY'): canvas.convert('RGB').save('base_noband.png')
# band over the tower base
canvas=Image.composite(Image.new('RGBA',(W,H),DTEAL+(255,)),canvas,g)
if os.environ.get('BASEONLY'):
    canvas.convert('RGB').save('base_band.png'); sys.exit(0)
mk=Image.new('L',(W,H),0); dd=ImageDraw.Draw(mk)
dd.text((X,BASE),'PARIS',font=f,fill=255,anchor='ls')
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(mk.filter(ImageFilter.GaussianBlur(12)).point(lambda q:int(q*0.75)))
canvas.alpha_composite(sh.transform((W,H),Image.AFFINE,(1,0,-8,0,1,-12)))
c=Image.new('RGBA',(W,H),WHITE+(255,)); c.putalpha(mk); canvas.alpha_composite(c)
d=ImageDraw.Draw(canvas); bt='ROTEIRO DE 4 DIAS COM PREÇOS'; fb=font('ExtraBold',62)
bw=d.textlength(bt,font=fb); by=BASE+18
d.rounded_rectangle([X,by,X+bw+56,by+86],radius=14,fill=RED); d.text((X+28,by+44),bt,font=fb,fill=WHITE,anchor='lm')
canvas.convert('RGB').save('paris7_f%s.jpg'%foto,quality=93)
