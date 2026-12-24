"""Máscara de la persona SIN pantalla verde (Robust Video Matting, onnx). Usado en reel10.

1. Bajar rvm_mobilenetv3_fp32.onnx de github.com/PeterL1n/RobustVideoMatting/releases (v1.0.0).
2. Guardar el corte final (ya a x1.2) como <dir>/rgb.npy: uint8 (cuadros, 960, 540, 3).
3. En paralelo: python3 -I scripts/matte_rvm.py 0 2 <job> <dir> <modelo.onnx> y lo mismo con 1 2 -> <dir>/a0.npy y a1.npy
4. scripts/matte_encode.py <dir> <audio> <salida.webm>
"""
import onnxruntime as ort, numpy as np, subprocess, sys, json
i,n=int(sys.argv[1]),int(sys.argv[2])
import os
J=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','jobs',sys.argv[3],'')
D,MODEL=sys.argv[4:6]
W,H=540,960
K=json.load(open(J+'keep.json'))
b=[round(x/K.get('speed',1)*30) for x in K['bounds']]
raw=np.lib.format.open_memmap(f'{D}/rgb.npy','r')
N=len(raw); lo,hi=N*i//n,N*(i+1)//n
A=np.lib.format.open_memmap(f'{D}/a{i}.npy','w+',np.uint8,(hi-lo,H,W))
so=ort.SessionOptions(); so.intra_op_num_threads=2
s=ort.InferenceSession(MODEL,so)
z=[np.zeros((1,1,1,1),np.float32)]*4; rec=z
def run(k,rec):
    o=s.run(None,{'src':(raw[k].transpose(2,0,1)[None]/255).astype(np.float32),'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':np.array([.6],np.float32)})
    return o[1],o[2:]
for k in range(lo,hi):
    if k==lo or any(abs(k-x)<=1 for x in b[1:]):
        rec=z
        for q in (3,2,1,0): _,rec=run(min(k+q,N-1),rec)
    a,rec=run(k,rec)
    A[k-lo]=(a[0,0]*255+.5).astype(np.uint8)
A.flush(); print('ok',i,flush=True)
