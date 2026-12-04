# Solo ganancia: nivela cada escena a -16 LUFS y sube 2-3.5 dB en las frases de impacto (sin EQ, sin compresión).
import sys,numpy as np
from scipy.io import wavfile
import wave
src,out=sys.argv[1:3]
w=wave.open(src);sr=w.getframerate();ch=w.getnchannels()
a=np.frombuffer(w.readframes(w.getnframes()),np.uint8).reshape(-1,3)
x=(a[:,0].astype(np.int32)|(a[:,1].astype(np.int32)<<8)|(a[:,2].astype(np.int32)<<16));x=np.where(x>=1<<23,x-(1<<24),x)/2**23
x=x.reshape(-1,ch).astype(np.float64)
SCN=[(0,8.02,-39.8),(8.02,12.67,-42.5),(12.67,19.53,-48.5),(19.53,27.06,-46.7),(27.06,32.86,-42.4),(32.86,99,-48.8)]
IMP=[(2.78,4.06,2),(6.90,7.86,2),(17.75,19.47,2),(25.29,26.99,2),(30.07,32.95,2),(36.11,37.15,2.5),(37.59,39.93,3.5)]
TARGET=-16.0
t=np.arange(len(x))/sr
g=np.zeros(len(x))
for a0,b0,l in SCN: g[(t>=a0)&(t<b0)]=TARGET-l
def smooth(sig,ms):
    k=int(sr*ms/1000);ker=np.ones(k)/k;return np.convolve(sig,ker,mode='same')
g=smooth(g,30)
e=np.zeros(len(x))
for a0,b0,db in IMP: e[(t>=a0-0.06)&(t<b0+0.08)]=db
g=g+smooth(e,150)
y=x*(10**(g/20))[:,None]
pk=20*np.log10(np.abs(y).max()); print('peak',round(pk,2))
if pk>-1.0: y*=10**((-1.0-pk)/20); print('bajo',round(-1-pk,2),'dB global')
wavfile.write(out,sr,y.astype(np.float32))
