import numpy as np, glob, os
from PIL import Image
from scipy import ndimage as ndi
fs=sorted(glob.glob('/tmp/mc/rf/*.png'))
F=np.stack([np.asarray(Image.open(f).convert('RGB')) for f in fs]).astype(np.int16)
plate0=np.median(F,axis=0)
regs={'razor':(0,775,95,885),'clipper':(78,825,148,965),'scissors':(148,795,238,935),
'comb':(228,865,338,980),'spray':(333,825,418,955),'shaver':(413,875,495,1005)}
def mask_of(fr,pl,thr=40):
    d=np.abs(fr-pl).max(2); m=ndi.binary_opening(d>thr,iterations=1)
    lab,n=ndi.label(m)
    if n==0: return m
    sz=ndi.sum(m,lab,range(1,n+1)); return lab==(np.argmax(sz)+1)
tiles=[]
for k,(x0,y0,x1,y1) in regs.items():
    R=F[:,y0:y1,x0:x1]; P0=plate0[y0:y1,x0:x1]
    ws=[]
    for t in range(len(F)):
        m=mask_of(R[t],P0); xs=np.where(m.any(0))[0]
        ws.append(xs.max()-xs.min() if len(xs) else 0)
    ws=np.array(ws); thin=np.argsort(ws)[:25]; wide=int(np.argmax(ws))
    # plate: per pixel, among thin frames choose median
    P=np.median(R[thin],axis=0)
    fr=R[wide]; d=np.abs(fr-P).max(2)
    m=d>40
    m=ndi.binary_closing(m,structure=np.ones((3,7)),iterations=1)
    m=ndi.binary_fill_holes(m); m=ndi.binary_opening(m,iterations=1)
    lab,n=ndi.label(m); sz=ndi.sum(m,lab,range(1,n+1)); m=lab==(np.argmax(sz)+1)
    ys,xs=np.where(m); c=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1))
    rgba=np.dstack([fr.astype(np.uint8),(m*255).astype(np.uint8)])[c]
    Image.fromarray(rgba).save(f'/tmp/mc/spr/{k}_raw.png')
    print(k,wide,ws.max(),ws.min(),rgba.shape)
    im=Image.fromarray(rgba); bg=Image.new('RGBA',im.size,(255,0,255,255)); bg.alpha_composite(im)
    tiles.append(bg.resize((im.width*4,im.height*4),Image.NEAREST))
W=Image.new('RGB',(sum(t.width for t in tiles)+60,max(t.height for t in tiles)),'white');x=0
for t in tiles: W.paste(t,(x,0)); x+=t.width+10
W.save('/tmp/mc/spr_check.png')
