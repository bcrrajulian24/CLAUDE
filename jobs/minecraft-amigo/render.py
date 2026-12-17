import numpy as np, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFilter
CELL=5; FPS=30; DUR=9.875; N=int(round(DUR*FPS)); Y0=1380; OH=540
SPIN=3.8; BOB=1.9; AMP=9
items=[('razor',150,1560,0.3),('clipper',268,1715,2.1),('scissors',430,1645,4.0),
       ('comb',596,1768,1.2),('spray',762,1700,5.1),('shaver',905,1792,3.3)]
spr={}
for k,*_ in items:
    im=Image.open(f'/tmp/mc/spr/{k}.png').convert('RGBA')
    spr[k]=im.resize((im.width*CELL,im.height*CELL),Image.NEAREST)
# static shadows layer
sh=Image.new('RGBA',(1080,OH),(0,0,0,0)); d=ImageDraw.Draw(sh)
for k,cx,cy,ph in items:
    w=spr[k].width*0.95; yb=cy+spr[k].height/2+55-Y0
    d.ellipse([cx-w/2,yb-13,cx+w/2,yb+13],fill=(25,20,15,120))
sh=sh.resize((270,OH//4),Image.BILINEAR).filter(ImageFilter.GaussianBlur(2.2)).resize((1080,OH),Image.BILINEAR)
def frame(t):
    f=sh.copy()
    for k,cx,cy,ph in items:
        s=spr[k]; th=2*math.pi*t/SPIN+ph; c=math.cos(th)
        w=max(int(round(abs(c)*s.width)),CELL)
        im=s.resize((w,s.height),Image.NEAREST)
        if c<0: im=im.transpose(Image.FLIP_LEFT_RIGHT)
        if abs(c)<0.25:  # edge-on: darken a bit
            a=np.asarray(im).copy(); a[...,:3]=(a[...,:3]*0.75).astype(np.uint8); im=Image.fromarray(a)
        dy=AMP*math.sin(2*math.pi*t/BOB+ph*1.7)
        f.alpha_composite(im,(int(cx-w/2),int(cy-s.height/2+dy-Y0)))
    return f
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='test':
        frame(float(sys.argv[2])).save('/tmp/mc/ovtest.png'); sys.exit()
    out=sys.stdout.buffer
    for i in range(N): out.write(frame(i/FPS).tobytes())
