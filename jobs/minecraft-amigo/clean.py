import numpy as np
from PIL import Image
from scipy import ndimage as ndi
def beige(c):
    r,g,b=c[...,0].astype(int),c[...,1].astype(int),c[...,2].astype(int)
    lum=(r+g+b)/3
    return (r>=g)&(g>=b-5)&(r-b>18)&(lum>110)
def clean(rgba,keep_beige=False):
    a=rgba[...,3]>0; c=rgba[...,:3]
    for _ in range(6):
        out=~a; edge=ndi.binary_dilation(out)&a
        rem=edge&beige(c) if not keep_beige else np.zeros_like(a)
        nb=ndi.convolve(a.astype(int),np.array([[0,1,0],[1,0,1],[0,1,0]]),mode='constant')
        rem|=a&(nb<=1)
        if not rem.any(): break
        a&=~rem
    lab,n=ndi.label(a); sz=ndi.sum(a,lab,range(1,n+1)); a=lab==(np.argmax(sz)+1)
    a=ndi.binary_fill_holes(a)
    ys,xs=np.where(a); cc=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1))
    o=rgba.copy(); o[...,3]=a*255; return o[cc]
out={}
for k in ['razor','clipper','comb','spray','shaver']:
    out[k]=clean(np.asarray(Image.open(f'/tmp/mc/spr/{k}_px.png')), keep_beige=False)
# scissors
col=np.load('/tmp/mc/sc_cells.npy'); H,W,_=col.shape
yy,xx=np.mgrid[0:H,0:W]
a=np.zeros((H,W),bool)
# blades from extraction diff: use dark-outline enclosed region rows 9..27
blade=np.asarray(Image.open('/tmp/mc/spr/scissors_px.png'))
# simpler: blades = cells not beige and not too dark-brown bg in rows 9..27, cols 7..27 (V shape) -> take from lum/colour
c=col.astype(int); lum=c.mean(2)
bluish=(c[...,2]>=c[...,0]-5)
v=(yy>=9)&(yy<=27)&(xx>=7)&(xx<=27)&((bluish&(lum<90))|(lum>150)&bluish|(c[...,0]>180)&(c[...,1]>150)&(c[...,2]<140)&(yy>=23))
v=ndi.binary_fill_holes(ndi.binary_closing(v,iterations=1))
lab,n=ndi.label(v); sz=ndi.sum(v,lab,range(1,n+1)); v=lab==(np.argmax(sz)+1)
OUT=np.array([18,18,28]); FILL=np.array([62,70,94]); HI=np.array([96,106,132])
img=c.copy().astype(np.float32)
# loops
def ell(cy,cx,ry,rx): return ((yy-cy)/ry)**2+((xx-cx)/rx)**2
L=np.zeros((H,W),bool); Lin=np.zeros((H,W),bool); Lhole=np.zeros((H,W),bool)
for cx in (10,23):
    e=ell(37,cx,6.3,7.3); L|=e<=1; Lin|=e<=0.62; Lhole|=ell(37,cx,2.2,2.4)<=1
shank=(yy>=27)&(yy<=32)&(xx>=12)&(xx<=21)&(np.abs(xx-16.5)<=(2+(yy-27)*0.9))
L|=shank
img[L]=OUT; img[(Lin|shank&ndi.binary_erosion(L))&~Lhole]=FILL
hi=Lin&(yy<=34)&~Lhole&((ell(37,10,6.3,7.3)<=1)&(xx<10)|(ell(37,23,6.3,7.3)<=1)&(xx<23)); img[hi&(ell(35,10,4,4)<=1)|(hi&(ell(35,23,4,4)<=1))]=HI
holeedge=ndi.binary_dilation(Lhole)&~Lhole&L; img[holeedge]=OUT
A=(v|L)&~Lhole
rgba=np.dstack([np.clip(img,0,255).astype(np.uint8),(A*255).astype(np.uint8)])
ys,xs=np.where(A); rgba=rgba[ys.min():ys.max()+1,xs.min():xs.max()+1]
out['scissors']=rgba
tiles=[]
for k,v_ in out.items():
    Image.fromarray(v_).save(f'/tmp/mc/spr/{k}.png')
    im=Image.fromarray(v_); bg=Image.new('RGBA',im.size,(230,210,180,255)); bg.alpha_composite(im)
    tiles.append(bg.resize((im.width*10,im.height*10),Image.NEAREST))
Wd=Image.new('RGB',(sum(t.width for t in tiles)+60,max(t.height for t in tiles)),'white');x=0
for t in tiles: Wd.paste(t,(x,0)); x+=t.width+10
Wd.save('/tmp/mc/spr_clean.png')
