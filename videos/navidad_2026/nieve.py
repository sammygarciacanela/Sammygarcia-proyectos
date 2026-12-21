# Capa navideña para todo el video: nieve suave que cae, destellos que titilan y un marco fino rojo/dorado.
import sys,subprocess,numpy as np,cv2
IN,OUT=sys.argv[1:3]; W,H,FPS=1080,1920,30
rng=np.random.default_rng(2026)
NP=110
x=rng.uniform(0,W,NP); y=rng.uniform(0,H,NP); r=rng.uniform(1.6,6.0,NP)
vy=30+r*14+rng.uniform(0,20,NP); amp=rng.uniform(8,30,NP); ph=rng.uniform(0,6.28,NP); al=rng.uniform(0.35,0.85,NP)
SP=[]  # destellos: (x,y,t0,dur,size)
def nuevo(t): return [rng.uniform(40,W-40),rng.uniform(40,H-40),t,rng.uniform(0.7,1.3),rng.uniform(10,22)]
# marco fijo
fr=np.zeros((H,W),np.float32); fg=np.zeros((H,W),np.float32)
cv2.rectangle(fr,(26,26),(W-27,H-27),1.0,5,cv2.LINE_AA)
cv2.rectangle(fg,(36,36),(W-37,H-37),1.0,2,cv2.LINE_AA)
fr=cv2.GaussianBlur(fr,(0,0),0.8); fg=cv2.GaussianBlur(fg,(0,0),0.7)
RED=np.array([46,16,200],np.float32); GOLD=np.array([76,201,242],np.float32)
dec=subprocess.Popen(['ffmpeg','-v','error','-i',IN,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
i=0
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    t=i/FPS; img=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
    snow=np.zeros((H,W),np.float32)
    yy=(y+vy*t)%(H+40)-20; xx=(x+amp*np.sin(0.8*t+ph))%W
    for k in range(NP): cv2.circle(snow,(int(xx[k]),int(yy[k])),int(r[k]),float(al[k]),-1,cv2.LINE_AA)
    while len(SP)<9: SP.append(nuevo(t-rng.uniform(0,1)))
    for s in list(SP):
        u=(t-s[2])/s[3]
        if u>=1: SP.remove(s); continue
        if u<0: continue
        a=np.sin(np.pi*u); L=int(s[4]*(0.6+0.4*a)); cx,cy=int(s[0]),int(s[1])
        cv2.line(snow,(cx-L,cy),(cx+L,cy),0.9*a,2,cv2.LINE_AA); cv2.line(snow,(cx,cy-L),(cx,cy+L),0.9*a,2,cv2.LINE_AA)
        d=int(L*0.45); cv2.line(snow,(cx-d,cy-d),(cx+d,cy+d),0.6*a,1,cv2.LINE_AA); cv2.line(snow,(cx-d,cy+d),(cx+d,cy-d),0.6*a,1,cv2.LINE_AA)
        cv2.circle(snow,(cx,cy),3,a,-1,cv2.LINE_AA)
    glow=cv2.GaussianBlur(snow,(0,0),4)*0.6; snow=np.clip(cv2.GaussianBlur(snow,(0,0),1.0)+glow,0,1)[...,None]
    img=img*(1-snow)+255*snow
    a1=(fr*0.85)[...,None]; img=img*(1-a1)+RED*a1
    a2=(fg*0.8)[...,None]; img=img*(1-a2)+GOLD*a2
    enc.stdin.write(np.clip(img,0,255).astype(np.uint8).tobytes()); i+=1
enc.stdin.close(); enc.wait(); print('frames',i)
