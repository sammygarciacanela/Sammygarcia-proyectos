# Reel Navidad 2026: momentos de cada persona abriendo su regalo + su foto con Sammy, música navideña original.
# Sin audio original (Sammy pondrá el voice-over). 1080x1920, 30 fps. Cortes alineados al pulso de la música (0.5 s = 120 bpm).
import sys,os,json,subprocess,numpy as np,cv2
SRC,FOT,OUT=sys.argv[1:4]
W,H,FPS=1080,1920,30
# (archivo, [(ini,fin)...])  - solo los momentos con acción: recibe, saca el regalo, reacciona
PLAN=[('resumen',None,6.5),
      ('v','IMG_6262.MOV',[(5.0,8.0),(26.0,29.5),(33.0,38.5)]),
      ('v','IMG_6263.MOV',[(0.0,2.5),(14.0,18.0),(39.0,45.5)]),
      ('v','IMG_3814.MOV',[(9.0,12.0),(20.5,25.0),(49.5,56.0)]),
      ('f','IMG_6276.jpg',2.5),
      ('f','IMG_6275.jpg',2.5),
      ('v','IMG_3821.MOV',[(0.0,3.0),(5.0,8.0),(23.0,26.0),(33.0,37.0)]),
      ('f','IMG_6273.jpg',2.5),
      ('v','IMG_3825.mov',[(0.3,3.8),(9.0,12.0),(19.0,24.0)]),
      ('f','IMG_6270.jpg',2.5),
      ('v','IMG_3829.MOV',[(9.0,12.0),(19.0,22.0),(25.5,29.0),(35.5,40.5)]),
      ('f','IMG_6269.jpg',2.5),
      ('v','IMG_6265.mov',[(1.5,5.0),(12.5,15.0),(25.5,30.0)]),
      ('f','IMG_6266.jpg',2.5),
      ('resumen',None,6.5)]
def q(x): return round(x*2)/2  # duración múltiplo de 0.5 s (un pulso)
enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
def frames_video(f,a,b):
    d=q(b-a); n=int(round(d*FPS))
    p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-ss',f'{a:.3f}','-i',f,'-t',f'{d+0.2:.3f}','-vf',
        f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},eq=saturation=1.08:contrast=1.03','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    last=None
    for i in range(n):
        buf=p.stdout.read(W*H*3)
        if len(buf)<W*H*3: break
        last=np.frombuffer(buf,np.uint8).reshape(H,W,3); yield last
    else: i=n
    p.stdout.close(); p.wait()
    for _ in range(n-i-1 if last is not None and i<n-1 else 0): yield last
def foto(f,d):
    im=cv2.imread(f); h,w=im.shape[:2]
    bg=cv2.resize(im,(W,int(h*W/w))); y0=(bg.shape[0]-H)//2
    bg=bg[max(0,y0):max(0,y0)+H] if bg.shape[0]>=H else cv2.resize(im,(W,H))
    bg=cv2.GaussianBlur(cv2.resize(bg,(W//8,H//8)),(0,0),6); bg=cv2.resize(bg,(W,H)); bg=(bg*0.55).astype(np.uint8)
    pw=960; ph=int(h*pw/w); ph=min(ph,1500); fr=cv2.resize(im,(pw,int(h*pw/w)))[:ph]
    card=np.full((ph+40,pw+40,3),255,np.uint8); card[20:20+ph,20:20+pw]=fr
    n=int(round(d*FPS))
    for i in range(n):
        u=i/max(n-1,1); s=1.0+0.05*u
        c=cv2.resize(card,None,fx=s,fy=s); ch,cw=c.shape[:2]
        out=bg.copy(); x=(W-cw)//2; y=(H-ch)//2-40
        sh=out[y+18:y+18+ch,x+10:x+10+cw]; out[y+18:y+18+ch,x+10:x+10+cw]=(sh*0.6).astype(np.uint8)
        xs,ys=max(0,-x),max(0,-y); out[max(0,y):y+ch,max(0,x):x+cw]=c[ys:ys+min(ch,H-max(0,y)),xs:xs+min(cw,W-max(0,x))]
        yield out
def fin(last,d):
    base=cv2.GaussianBlur(last,(0,0),18); base=(base*0.45).astype(np.uint8); n=int(round(d*FPS))
    for i in range(n): yield base

# --- Página final: collage de todas las fotos (arriba) y todos los videos en movimiento (abajo) + franja de texto
RES_FOTOS=['IMG_6276.jpg','IMG_6275.jpg','IMG_6273.jpg','IMG_6270.jpg','IMG_6269.jpg','IMG_6266.jpg']
RES_VIDEOS=[('IMG_6262.MOV',33.0),('IMG_6263.MOV',39.0),('IMG_3814.MOV',49.5),('IMG_3821.MOV',33.0),('IMG_3825.mov',19.0),('IMG_3829.MOV',35.5),('IMG_6265.mov',25.5)]
G=12; TH=330
def cajas():
    out=[]; wp=(W-4*G)//3
    for k in range(6): out.append((G+(k%3)*(wp+G),70+(k//3)*(TH+G),wp,TH))
    w4=(W-5*G)//4
    for k in range(4): out.append((G+k*(w4+G),1170,w4,TH))
    for k in range(3): out.append((G+k*(wp+G),1170+TH+G,wp,TH))
    return out
def recorte(img,w,h,fy=0.30):
    ih,iw=img.shape[:2]; s=max(w/iw,h/ih); r=cv2.resize(img,(int(iw*s+1),int(ih*s+1)))
    y=int(min(max(0,(r.shape[0]-h)*fy),r.shape[0]-h)); x=(r.shape[1]-w)//2; return r[y:y+h,x:x+w]
def clip_tile(f,a,w,h,n):
    sw=w; fh=int(round(sw*16/9/2))*2
    p=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',f'{a:.2f}','-i',f,'-t',f'{n/FPS+0.3:.2f}','-vf',
        f'fps={FPS},scale={sw}:{fh}','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    fr=np.frombuffer(p[:len(p)//(sw*fh*3)*(sw*fh*3)],np.uint8).reshape(-1,fh,sw,3)
    return [recorte(fr[min(i,len(fr)-1)],w,h,0.18) for i in range(n)]
def resumen(d):
    n=int(round(d*FPS)); bx=cajas()
    yy=np.linspace(0,1,H)[:,None,None]; bg=(np.array([28,15,122])*(1-yy)+np.array([16,7,58])*yy).astype(np.float32)*np.ones((H,W,3),np.float32)
    band=bg.copy(); cv2.rectangle(band,(G,760),(W-G,1158),(46,61,15),-1); bg=band
    tiles=[]
    for k,f in enumerate(RES_FOTOS): tiles.append(('f',recorte(cv2.imread(f'{FOT}/{f}'),bx[k][2],bx[k][3],0.12)))
    for k,(f,a) in enumerate(RES_VIDEOS): tiles.append(('v',clip_tile(f'{SRC}/{f}',a,bx[6+k][2],bx[6+k][3],n)))
    for i in range(n):
        t=i/FPS; out=bg.copy()
        for k,(kind,tl) in enumerate(tiles):
            u=min(max((t-0.12*k)/0.35,0),1)
            if u<=0: continue
            im=tl if kind=='f' else tl[i]; x,y,w,h=bx[k]
            e=1-(1-u)**3; s=0.6+0.4*e
            if s<0.999:
                im=cv2.resize(im,(max(1,int(w*s)),max(1,int(h*s)))); x+= (w-im.shape[1])//2; y+=(h-im.shape[0])//2; w,h=im.shape[1],im.shape[0]
            card=cv2.copyMakeBorder(im,4,4,4,4,cv2.BORDER_CONSTANT,value=(255,255,255)).astype(np.float32)
            reg=out[y-4:y+h+4,x-4:x+w+4]; out[y-4:y+h+4,x-4:x+w+4]=reg*(1-e)+card*e
        yield np.clip(out,0,255).astype(np.uint8)

if os.environ.get('SOLO_FIN'): PLAN=PLAN[-1:]
T=0; marks=[]; last=None
for kind,f,x in PLAN:
    t0=T
    if kind=='v':
        for a,b in x:
            for fr in frames_video(f'{SRC}/{f}',a,b): enc.stdin.write(fr.tobytes()); last=fr; T+=1/FPS
    elif kind=='f':
        for fr in foto(f'{FOT}/{f}',x): enc.stdin.write(fr.tobytes()); last=fr; T+=1/FPS
    else:
        for fr in resumen(x): enc.stdin.write(fr.tobytes()); T+=1/FPS
    marks.append((kind,f,round(t0,2),round(T,2)))
enc.stdin.close(); enc.wait()
json.dump(marks,open(OUT+'.json','w'),indent=0); print('TOT',round(T,2)); print(marks)
