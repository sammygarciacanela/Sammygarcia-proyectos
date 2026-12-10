# Reducción de ruido de fondo (pedida por Sammy): noisereduce estacionario, perfil de ruido tomado de las pausas de cada toma.
import sys,numpy as np,soundfile as sf,noisereduce as nr
W=sys.argv[1]
for n in (6086,6091,6094):
    a,sr=sf.read(f'{W}/a{n}_orig.wav'); r=np.load(f'{W}/rms{n}.npy'); f=sr//100
    th=np.percentile(r,15)+4
    idx=[i for i in range(len(r)) if r[i]<th]
    noise=np.concatenate([a[i*f:(i+1)*f] for i in idx])[:sr*8]
    y=nr.reduce_noise(y=a,sr=sr,y_noise=noise,stationary=True,prop_decrease=0.8,n_fft=2048)
    sf.write(f'{W}/a{n}.wav',y,sr,subtype='FLOAT'); print(n,'ruido',round(len(noise)/sr,1),'s')
