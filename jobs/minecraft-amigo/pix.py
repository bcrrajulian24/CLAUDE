import numpy as np, glob, json
from PIL import Image
from scipy import ndimage as ndi
fs=sorted(glob.glob('/tmp/mc/rf/*.png'))
F=np.stack([np.asarray(Image.open(f).convert('RGB')) for f in fs]).astype(np.float32)
plate0=np.median(F,axis=0)
regs={'razor':(0,775,95,885),'clipper':(78,825,148,965),'scissors':(148,795,238,935),
'comb':(228,865,338,980),'spray':(333,825,418,955),'shaver':(413,875,495,1005)}
sel={'razor':0,'clipper':162,'scissors':46,'comb':174,'spray':33,'shaver':32}
S=2.8
def cells(img,px,py):
    H,W,_=img.shape
    cy=np.floor((np.arange(H)-py)/S).astype(int)+1; cx=np.floor((np.arange(W)-px)/S).astype(int)+1
    return cy,cx
def score(img,px,py):
    cy,cx=cells(img,px,py); idx=cy[:,None]*(cx.max()+1)+cx[None,:]; n=np.bincount(idx.ravel()); t=0
    for c in range(3):
        v=img[...,c].ravel(); s1=np.bincount(idx.ravel(),v); s2=np.bincount(idx.ravel(),v*v); t+=(s2-s1*s1/np.maximum(n,1)).sum()
    return t
def cellify(img,px,py,fn):
    cy,cx=cells(img,px,py); Hc,Wc=cy.max()+1,cx.max()+1
    out=np.zeros((Hc,Wc)+img.shape[2:],np.float32)
    for i in range(Hc):
        for j in range(Wc):
            blk=img[cy==i][:,cx==j]
            # use center-ish pixels
            if blk.size: out[i,j]=fn(blk.reshape(-1,*img.shape[2:]),axis=0)
    return out
res={}
tiles=[]
for k,(x0,y0,x1,y1) in regs.items():
    R=F[:,y0:y1,x0:x1]; t=sel[k]; fr=R[t]
    big=np.asarray(Image.fromarray(fr.astype(np.uint8)).resize((fr.shape[1]*5,fr.shape[0]*5),Image.BICUBIC)).astype(np.float32)
    # phase search at 0.2px
    b=min((score(fr,px,py),px,py) for px in np.arange(0,S,0.2) for py in np.arange(0,S,0.2))
    px,py=b[1],b[2]
    # diff mask vs thin-frame plate
    m0=lambda fr_,pl: np.abs(fr_-pl).max(2)
    ws=[]
    for tt in range(len(F)):
        d=m0(R[tt],plate0[y0:y1,x0:x1])>40; xs=np.where(d.any(0))[0]; ws.append(xs.max()-xs.min() if len(xs) else 0)
    thin=np.argsort(ws)[:25]; P=np.median(R[thin],axis=0)
    D=(m0(fr,P)>40).astype(np.float32)
    col=cellify(fr,px,py,np.median); Dc=cellify(D[...,None],px,py,np.mean)[...,0]>0.5
    lum=col.mean(2); dark=lum<70
    a=Dc|(dark&ndi.binary_dilation(Dc,iterations=1))
    a=ndi.binary_fill_holes(a)
    lab,n=ndi.label(a); sz=ndi.sum(a,lab,range(1,n+1)); a=lab==(np.argmax(sz)+1)
    ys,xs=np.where(a); c=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1))
    rgba=np.dstack([np.clip(col,0,255).astype(np.uint8),(a*255).astype(np.uint8)])[c]
    Image.fromarray(rgba).save(f'/tmp/mc/spr/{k}_px.png')
    print(k,(px,py),rgba.shape)
    im=Image.fromarray(rgba); bg=Image.new('RGBA',im.size,(255,0,255,255)); bg.alpha_composite(im)
    tiles.append(bg.resize((im.width*10,im.height*10),Image.NEAREST))
W=Image.new('RGB',(sum(t.width for t in tiles)+60,max(t.height for t in tiles)),'white');x=0
for t in tiles: W.paste(t,(x,0)); x+=t.width+10
W.save('/tmp/mc/spr_px.png')
