# Posición de "Don Luis" sobre la madera del trineo: se detecta el arco naranja y se toma el tramo a la derecha del vértice.
import sys,json,subprocess,numpy as np,cv2
vid,posf=sys.argv[1:3]
W,H=1320,1746;FPS=30
P=json.load(open(posf))
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',vid,'-vf',f'fps={FPS}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
sp=[]
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    m=cv2.inRange(cv2.cvtColor(f,cv2.COLOR_BGR2HSV),(0,100,30),(22,255,230)); m[:1150]=0
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    ys,xs=np.nonzero(m)
    if len(xs)<500: sp.append(sp[-1] if sp else [660,1400]); continue
    i=np.argmin(ys); xc=min(xs[i]+210,W-230)
    col=ys[np.abs(xs-xc)<6]
    y=(col.min()+min(col.max(),col.min()+60))/2 if len(col) else ys[i]
    sp.append([float(xc),float(y)])
sp=np.array(sp); kz=7; ker=np.ones(kz)/kz
P['Don Luis']=np.stack([np.convolve(np.pad(sp[:,j],(kz//2,kz//2),mode='edge'),ker,'valid') for j in range(2)],1).tolist()
json.dump(P,open(posf,'w')); print('ok',len(sp))
