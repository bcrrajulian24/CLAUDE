import numpy as np, glob
from PIL import Image
from scipy import ndimage as ndi
fs=sorted(glob.glob('/tmp/mc/rf/*.png'))
F=np.stack([np.asarray(Image.open(f).convert('RGB')) for f in fs]).astype(np.int16)
pl=np.median(F,axis=0)
regs={'razor':(0,775,95,885),'clipper':(78,825,148,965),'comb':(228,865,338,980),'shaver':(413,875,495,1005)}
for k,(x0,y0,x1,y1) in regs.items():
    ws=[];tops=[]
    for t in range(0,len(F),3):
        d=np.abs(F[t,y0:y1,x0:x1]-pl[y0:y1,x0:x1]).max(2)>40
        d=ndi.binary_opening(d)
        xs=np.where(d.any(0))[0]; ys=np.where(d.any(1))[0]
        ws.append(int(xs.max()-xs.min()) if len(xs) else 0); tops.append(int(ys.max()) if len(ys) else 0)
    print(k,'w',ws); print(k,'bottom',tops)
