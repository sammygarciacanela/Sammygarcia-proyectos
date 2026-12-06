# Seguimiento: CSRT reiniciado en cada marca manual (1 s) + corrección lineal del desvío hacia la marca siguiente.
import sys,json,subprocess,numpy as np,cv2
vid,marcas,out=sys.argv[1:4]
M=json.load(open(marcas)); M.pop('_nota')
W,H=1320,1746;k=0.5;FPS=30
SZ={'Sammy':(80,120),'Rubén':(80,110),'María José':(120,160),'Alonso':(110,160)}
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',vid,'-vf',f'fps={FPS}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
frames=[]
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    frames.append(cv2.resize(np.frombuffer(b,np.uint8).reshape(H,W,3),None,fx=k,fy=k))
N=len(frames); res={}
for nm,kf in M.items():
    w,h=SZ[nm]; pos=np.zeros((N,2))
    for s in range(len(kf)):
        f0=s*FPS; f1=min((s+1)*FPS,N-1)
        if f0>=N: break
        cx,cy=kf[s]; t=cv2.TrackerCSRT_create(); t.init(frames[f0],(int((cx-w/2)*k),int((cy-h/2)*k),int(w*k),int(h*k)))
        tr=[np.array([cx,cy],float)]
        for f in range(f0+1,f1+1):
            ok,bx=t.update(frames[f])
            tr.append(np.array([(bx[0]+bx[2]/2)/k,(bx[1]+bx[3]/2)/k]) if ok else tr[-1])
        tr=np.array(tr)
        end=np.array(kf[s+1],float) if s+1<len(kf) else tr[-1]
        err=end-tr[-1]
        # si el tracker se fue lejos (>120 px), usar interpolación lineal pura entre marcas
        if np.linalg.norm(err)>120: tr=np.linspace(np.array(kf[s],float),end,len(tr))
        else: tr=tr+np.linspace(0,1,len(tr))[:,None]*err
        pos[f0:f1+1]=tr
    # suavizado (media móvil 0.3 s)
    kz=9; ker=np.ones(kz)/kz
    pos=np.stack([np.convolve(np.pad(pos[:,i],(kz//2,kz//2),mode='edge'),ker,'valid') for i in range(2)],1)
    res[nm]=pos.tolist()
# Jimmy (acostado): CSRT continuo sobre todo el cuerpo
t=cv2.TrackerCSRT_create(); t.init(frames[0],(int(580*k),int(950*k),int(620*k),int(450*k))); jp=[]
for f in range(N):
    if f: ok,bx=t.update(frames[f])
    else: bx=(580*k,950*k,620*k,450*k)
    jp.append([(bx[0]+bx[2]*0.5)/k,(bx[1]+bx[3]*0.42)/k])
jp=np.array(jp); kz=7; ker=np.ones(kz)/kz
res['Jimmy']=np.stack([np.convolve(np.pad(jp[:,i],(kz//2,kz//2),mode='edge'),ker,'valid') for i in range(2)],1).tolist()
# Trineo: ver trineo.py
json.dump(res,open(out,'w')); print('ok',N)
