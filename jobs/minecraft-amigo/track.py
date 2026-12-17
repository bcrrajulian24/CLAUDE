import numpy as np, glob, json
from PIL import Image
fs=sorted(glob.glob('/tmp/mc/rf/*.png'))
F=np.stack([np.asarray(Image.open(f).convert('RGB')) for f in fs]).astype(np.int16)  # T,H,W,3
T=len(F)
boxes={'razor':(8,795,82,862),'clipper':(90,850,128,950),'scissors':(172,812,218,918),
'comb':(238,893,328,962),'spray':(342,845,402,942),'shaver':(425,893,472,992)}
out={}
for k,(x0,y0,x1,y1) in boxes.items():
    tpl=F[0,y0:y1,x0:x1]
    offs=[]
    for t in range(T):
        best=None
        for dy in range(-30,31):
            if y0+dy<0 or y1+dy>F.shape[1]: continue
            d=np.abs(F[t,y0+dy:y1+dy,x0:x1]-tpl).mean()
            if best is None or d<best[0]: best=(d,dy)
        offs.append(best[1])
    out[k]=offs
    print(k, min(offs), max(offs), offs[:60:3])
json.dump(out,open('/tmp/mc/offs.json','w'))
