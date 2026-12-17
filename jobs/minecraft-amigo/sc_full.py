import numpy as np
from PIL import Image, ImageDraw
import sys
sys.path.insert(0,'/tmp/mcs')
exec(open('/tmp/mcs/pix.py').read().split('res={}')[0])
x0,y0,x1,y1=regs['scissors']; fr=F[46,y0:y1,x0:x1]
col=cellify(fr,0.8,0.8,np.median)
np.save('/tmp/mc/sc_cells.npy',col)
im=Image.fromarray(np.clip(col,0,255).astype(np.uint8)).resize((col.shape[1]*16,col.shape[0]*16),Image.NEAREST)
d=ImageDraw.Draw(im)
for i in range(col.shape[0]): d.text((0,i*16+2),str(i),fill=(255,0,0))
for j in range(col.shape[1]): d.text((j*16+2,0),str(j%10),fill=(0,255,0))
im.save('/tmp/mc/sc_cells.png'); print(col.shape)
