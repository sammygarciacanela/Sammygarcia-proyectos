# Reducción SUAVE de ruido ambiente (pedida por Sammy): perfil de ruido por toma, tomado de sus pausas.
import sys,numpy as np,noisereduce as nr
from scipy.io import wavfile
src,out,amt=sys.argv[1],sys.argv[2],float(sys.argv[3])
sr,x=wavfile.read(src); x=x.astype(np.float32)
SC=[(0,8.3,[(4.12,4.52)]),(8.3,13.07,[(12.86,13.07)]),(13.07,20.87,[(13.07,13.34),(15.95,16.62)]),
    (20.87,28.53,[(26.16,26.46),(24.44,24.56)]),(28.53,34.33,[(31.27,31.38),(34.02,34.33)]),
    (34.33,x.shape[0]/sr,[(38.72,39.38),(39.62,39.93)])]
y=np.zeros_like(x); P=int(0.25*sr)
for a,b,nz in SC:
    i0=max(0,int(a*sr)-P); i1=min(len(x),int(b*sr)+P)
    noise=np.concatenate([x[int(s*sr):int(e*sr)] for s,e in nz])
    seg=np.stack([nr.reduce_noise(y=x[i0:i1,c],sr=sr,y_noise=noise[:,c],stationary=True,prop_decrease=amt,n_fft=2048) for c in range(x.shape[1])],1)
    # pegar con fundidos cortos entre tomas
    j0,j1=int(a*sr),int(b*sr)
    y[j0:j1]=seg[j0-i0:j0-i0+(j1-j0)]
wavfile.write(out,sr,y)
