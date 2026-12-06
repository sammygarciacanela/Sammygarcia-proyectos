# Sigue a cada perro con CSRT (a media resolución, 30 cps). Cajas iniciales marcadas a mano (coordenadas originales).
import sys,json,subprocess,numpy as np,cv2
vid,out=sys.argv[1:3]
init=json.loads(sys.argv[3])   # {"nombre":[x,y,w,h], ...}
reinit=json.loads(sys.argv[4]) if len(sys.argv)>4 else {}  # {"frame":{"nombre":[x,y,w,h]}}
W,H=1320,1746; k=0.5
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',vid,'-vf','fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
tr={};res=[];n=0
def mk(f,box):
    t=cv2.TrackerCSRT_create(); t.init(f,tuple(int(v*k) for v in box)); return t
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=cv2.resize(np.frombuffer(b,np.uint8).reshape(H,W,3),None,fx=k,fy=k)
    cur={}
    if n==0:
        for nm,bx in init.items(): tr[nm]=mk(f,bx); cur[nm]=bx
    else:
        for nm,t in tr.items():
            ok,bx=t.update(f); cur[nm]=[v/k for v in bx] if ok else None
    for nm,bx in reinit.get(str(n),{}).items(): tr[nm]=mk(f,bx); cur[nm]=bx
    res.append(cur); n+=1
json.dump(res,open(out,'w')); print('frames',n)
