from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import sys
W,H=1920,1080; F='/home/claude/fonts/'
def font(n,s): return ImageFont.truetype(F+'Poppins-%s.ttf'%n,s)
RED=(163,48,47); WHITE=(255,255,255)
def paris(cv,x,base,S,anchor='ls'):
    f=font('Black',S); mk=Image.new('L',(W,H),0); ImageDraw.Draw(mk).text((x,base),'PARIS',font=f,fill=255,anchor=anchor)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(mk.filter(ImageFilter.GaussianBlur(12)).point(lambda q:int(q*0.75)))
    cv.alpha_composite(sh.transform((W,H),Image.AFFINE,(1,0,-8,0,1,-12)))
    c=Image.new('RGBA',(W,H),WHITE+(255,)); c.putalpha(mk); cv.alpha_composite(c)
    return mk.getbbox()
def tarja(cv,x,y,fs=62,align='l'):
    d=ImageDraw.Draw(cv); bt='ROTEIRO DE 4 DIAS COM PREÇOS'; fb=font('ExtraBold',fs)
    bw=d.textlength(bt,font=fb)+56
    if align=='c': x=x-bw/2
    if align=='r': x=x-bw
    # soft shadow
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([x,y,x+bw,y+fs*1.39],radius=14,fill=(0,0,0,110))
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)).transform((W,H),Image.AFFINE,(1,0,-4,0,1,-8)))
    d.rounded_rectangle([x,y,x+bw,y+fs*1.39],radius=14,fill=RED); d.text((x+28,y+fs*0.7),bt,font=fb,fill=WHITE,anchor='lm')
m=sys.argv[1]; import os; BASE=os.environ.get('B','bD2.png'); BASET=os.environ.get('BT','bD2t.png')
if m=='1':
    cv=ImageOps.mirror(Image.open(BASE).convert('RGB')).convert('RGBA')
    X=W-60; bb=paris(cv,X,968,330,'rs')
    d=ImageDraw.Draw(cv); bw=d.textlength('ROTEIRO DE 4 DIAS COM PREÇOS',font=font('ExtraBold',62))+56
    tarja(cv,X,986,62,'r')
elif m=='1b':
    cv=ImageOps.mirror(Image.open(BASE).convert('RGB')).convert('RGBA')
    bb=paris(cv,60,968,330,'ls'); tarja(cv,60,986)
elif m=='2':
    cv=ImageOps.mirror(Image.open(BASE).convert('RGB')).convert('RGBA')
    paris(cv,W//2,968,330,'ms'); tarja(cv,W//2,986,62,'c')
elif m=='3':
    cv=ImageOps.mirror(Image.open(BASET).convert('RGB')).convert('RGBA')
    tarja(cv,W-50,50,58,'r')
    paris(cv,W//2,1000,400,'ms')
cv.convert('RGB').save('lay%s.jpg'%m,quality=93)
cv.convert('RGB').resize((1280,720)).save('pl%s.jpg'%m)
