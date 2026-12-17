import numpy as np
from PIL import Image
import sys
fr=np.asarray(Image.open('/tmp/mc/rf/046.png').convert('RGB')).astype(np.float32)
# use region with sprites, upsample 8x nearest-free (bicubic) then test grid
def score(img,s,px,py):
    H,W,_=img.shape
    ys=np.arange(H); xs=np.arange(W)
    cy=np.floor((ys-py)/s).astype(int); cx=np.floor((xs-px)/s).astype(int)
    cy-=cy.min(); cx-=cx.min()
    idx=cy[:,None]*(cx.max()+1)+cx[None,:]
    n=np.bincount(idx.ravel())
    tot=0
    for c in range(3):
        v=img[...,c].ravel(); s1=np.bincount(idx.ravel(),v); s2=np.bincount(idx.ravel(),v*v)
        tot+=(s2-s1*s1/np.maximum(n,1)).sum()
    return tot
reg=(150,795,330,980)
img=fr[reg[1]:reg[3],reg[0]:reg[2]]
big=np.asarray(Image.fromarray(img.astype(np.uint8)).resize((img.shape[1]*4,img.shape[0]*4),Image.BICUBIC)).astype(np.float32)
res=[]
for s in np.arange(2.2,3.4,0.05):
    S=s*4; best=min((score(big,S,px,py),px,py) for px in np.arange(0,S,1.0) for py in np.arange(0,S,1.0))
    res.append((best[0],round(s,2),best[1],best[2]))
for r in sorted(res)[:6]: print(r)
