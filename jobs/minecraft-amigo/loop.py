import numpy as np, subprocess
raw=subprocess.run(['ffmpeg','-v','error','-i','/tmp/mc/ref_audio.wav','-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32); sr=8000
# spectral envelope frames
hop=80; win=512
fr=np.array([np.abs(np.fft.rfft(x[i:i+win]*np.hanning(win))) for i in range(0,len(x)-win,hop)])
fr=np.log1p(fr*10)
def sim(a,b): 
    a=a-a.mean(); b=b-b.mean(); return (a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum())
# compare segment starting at s2 with segment ending at ... find lag L such that frames t and t+L similar for t in [1.0,3.0]s
for L in np.arange(1.0,5.01,0.1):
    l=int(L*sr/hop); t0=int(1.0*sr/hop); t1=min(int(6.0*sr/hop)-l, len(fr)-l)
    if t1<=t0+20: continue
    print(round(L,1), round(sim(fr[t0:t1],fr[t0+l:t1+l]),3))
e=np.array([np.sqrt(np.mean(x[i:i+80]**2)) for i in range(0,len(x)-80,80)])
db=20*np.log10(e+1e-6)
fl=np.diff(db)
idx=np.argsort(fl)[::-1]
picked=[]
for i in idx:
    if all(abs(i-p)>25 for p in picked): picked.append(i)
    if len(picked)>=10: break
print(sorted((round(p*0.01,2),round(fl[p],1)) for p in picked))
