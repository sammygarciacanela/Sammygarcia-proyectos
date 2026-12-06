# Detecta perros cuadro a cuadro (YOLOv8n ONNX) y guarda las cajas
import sys,json,subprocess,numpy as np,onnxruntime as ort
vid,model,out=sys.argv[1:4]
W,H=1320,1746
sess=ort.InferenceSession(model)
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',vid,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
S=640; sc=S/max(W,H); nw,nh=int(W*sc),int(H*sc); px,py=(S-nw)//2,(S-nh)//2
import cv2
res=[];n=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    if n%2==0:  # 30 por segundo
        f=np.frombuffer(b,np.uint8).reshape(H,W,3)
        im=np.full((S,S,3),114,np.uint8); im[py:py+nh,px:px+nw]=cv2.resize(f,(nw,nh))
        x=im.transpose(2,0,1)[None].astype(np.float32)/255
        o=sess.run(None,{'images':x})[0][0].T  # 8400x84
        cls=o[:,4:]; sc_=cls[:,16]  # perro
        best=cls.max(1); keep=(sc_>0.15)
        bx=o[keep,:4]; s=sc_[keep]
        boxes=[[ (cx-w/2-px)/sc,(cy-h/2-py)/sc,(cx+w/2-px)/sc,(cy+h/2-py)/sc] for cx,cy,w,h in bx]
        idx=cv2.dnn.NMSBoxes([[a,b_,c-a,d-b_] for a,b_,c,d in boxes],s.tolist(),0.15,0.45)
        res.append(dict(t=n/60,boxes=[[*map(float,boxes[i]),float(s[i])] for i in np.array(idx).flatten()]))
    n+=1
json.dump(res,open(out,'w'))
print('frames',len(res),'promedio perros',np.mean([len(r['boxes']) for r in res]))
