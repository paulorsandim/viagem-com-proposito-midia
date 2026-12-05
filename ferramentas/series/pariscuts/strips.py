import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
c=sys.argv[1]; dur=float(sys.argv[2])
f=ImageFont.truetype('/home/claude/fonts/Poppins-ExtraBold.ttf',26)
rows=[]
for t in np.arange(0.5,dur,1.0):
    b=subprocess.run(['ffmpeg','-v','error','-ss','%.2f'%t,'-i','src_%s.mp4'%c,'-frames:v','1','-vf','crop=1920:300:0:760,scale=960:150','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    im=Image.frombytes('RGB',(960,150),b); d=ImageDraw.Draw(im); d.rectangle([0,0,70,34],fill='black'); d.text((4,2),'%d'%t,font=f,fill='yellow'); rows.append(im)
cols=2; n=len(rows); R=(n+cols-1)//cols
out=Image.new('RGB',(960*cols+10,150*R),'white')
for i,im in enumerate(rows): out.paste(im,((i//R)*970,(i%R)*150))
out.save('strips_%s.jpg'%c,quality=80)
