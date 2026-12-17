import numpy as np, glob
from PIL import Image
from scipy import ndimage as ndi
fs=sorted(glob.glob('/tmp/mc/rf/*.png'))
F=np.stack([np.asarray(Image.open(f).convert('RGB')) for f in fs])
plate=np.median(F,axis=0).astype(np.int16)
Image.fromarray(plate.astype(np.uint8)).save('/tmp/mc/plate.png')
regs={'razor':(0,775,95,885),'clipper':(78,825,148,965),'scissors':(148,795,238,935),
'comb':(228,865,338,980),'spray':(333,825,418,955),'shaver':(413,875,495,1005)}
for k,(x0,y0,x1,y1) in regs.items():
    best=None
    for t in range(len(F)):
        d=np.abs(F[t,y0:y1,x0:x1].astype(np.int16)-plate[y0:y1,x0:x1]).max(2)
        m=d>45
        m=ndi.binary_opening(m,iterations=1)
        lab,n=ndi.label(m)
        if n==0: continue
        sz=ndi.sum(m,lab,range(1,n+1)); i=np.argmax(sz)+1
        mm=lab==i
        ys,xs=np.where(mm); w=xs.max()-xs.min()
        if best is None or w>best[0]: best=(w,t)
    print(k,best)
sel={'razor':59,'clipper':71,'scissors':23,'comb':171,'spray':33,'shaver':32}
import os; os.makedirs('/tmp/mc/spr',exist_ok=True)
tiles=[]
for k,(x0,y0,x1,y1) in regs.items():
    t=sel[k]; fr=F[t,y0:y1,x0:x1]
    d=np.abs(fr.astype(np.int16)-plate[y0:y1,x0:x1]).max(2)
    m=ndi.binary_opening(d>45,iterations=1)
    lab,n=ndi.label(m); sz=ndi.sum(m,lab,range(1,n+1)); mm=lab==(np.argmax(sz)+1)
    mm=ndi.binary_fill_holes(ndi.binary_closing(mm,iterations=2))
    ys,xs=np.where(mm); c=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1))
    rgba=np.dstack([fr,(mm*255).astype(np.uint8)])[c]
    Image.fromarray(rgba).save(f'/tmp/mc/spr/{k}_raw.png')
    im=Image.fromarray(rgba); bg=Image.new('RGBA',im.size,(255,0,255,255)); bg.alpha_composite(im)
    tiles.append(bg.resize((im.width*4,im.height*4),Image.NEAREST))
W=Image.new('RGB',(sum(t.width for t in tiles)+60,max(t.height for t in tiles)),'white');x=0
for t in tiles: W.paste(t,(x,0)); x+=t.width+10
W.save('/tmp/mc/spr_check.png')
