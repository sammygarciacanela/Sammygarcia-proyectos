# Video "Cómo subir los códigos de producto en OneSource" (grabación de Zoom de Sammy).
# Mismo formato que el tutorial OneSource: 1920x1080, rótulo de paso arriba a la izquierda, cámara lenta
# sobre la pantalla, tarjetas de marca donde la pantalla está en blanco cargando.
# Cortes: silencios > 0.4 s se dejan en 0.3 s (audio y video juntos, a nivel de cuadro: sin desfase).
import sys,json,subprocess,numpy as np,cv2,soundfile as sf
W=sys.argv[1]; OUT=sys.argv[2]           # W: carpeta con in.mp4, raw.wav, rms.npy
FPS=25; SW,SH=1920,1440; OW,OH=1920,1080
# ---------- intervalos que se conservan (tiempo de origen)
BASE=[(12.45,36.75),(48.45,217.30)]   # sin la entrada en cámara ni el "Ok"
PRE=1.0   # portada: la voz entra al segundo
r=np.load(f'{W}/rms.npy'); sp=r>-45
sil=[];i=0;n=len(sp)
while i<n:
    if not sp[i]:
        j=i
        while j<n and not sp[j]: j+=1
        if j-i>=25: sil.append((i/100,j/100))
        i=j
    else: i+=1
KEEP=[]
for a,b in BASE:
    cur=a
    for s,e in sil:
        if e<=a or s>=b: continue
        c0,c1=max(s,a)+0.09,min(e,b)-0.09
        if c1-c0>0.08 and c0>cur: KEEP.append((cur,c0)); cur=c1
    KEEP.append((cur,b))
q=lambda t:round(t*FPS)/FPS
KEEP=[(q(a),q(b)) for a,b in KEEP if q(b)>q(a)]
def s2o(t):
    o=PRE
    for a,b in KEEP:
        if t<a: return o
        if t<=b: return o+t-a
        o+=b-a
    return o
TOT=PRE+sum(b-a for a,b in KEEP)
# ---------- modo visual por tiempo de origen
MODES=[(0,'card'),(24.3,'scr'),(48.45,'card'),(86.4,'scr')]
def mode(t): return [m for s,m in MODES if t>=s][-1]
def B(x0,y0,w): return (x0+w/2,y0+w*9/32,w)          # caja 16:9 -> (cx,cy,ancho)
TABLE=B(0,300,1920); ADD=B(880,820,1040); EDIT=B(340,300,1360)
CAM=[(0,(960,700,1680)),(12.6,(960,720,1500)),
     (24.3,B(940,960,900)),(29.6,B(940,960,900)),(30.4,B(0,300,1920)),(32.8,B(0,300,1920)),(48.0,B(0,300,1920)),
     (86.4,B(80,150,1700)),(89.2,B(80,150,1700)),(89.6,B(0,160,1920)),(92.6,B(0,160,1920)),(93.0,B(80,150,1700)),(95.6,B(80,150,1700)),(96.2,TABLE),
     (104.6,TABLE),(105.4,ADD),(109.6,ADD),(110.4,TABLE),(147.8,TABLE),(148.4,EDIT),(169.2,EDIT),(170.0,TABLE),
     (184.2,TABLE),(185.0,ADD),(188.2,ADD),(189.0,TABLE),(203.6,TABLE),(204.4,B(360,330,1280)),(208.4,B(360,330,1280)),(209.2,TABLE)]
def ease(u): u=min(max(u,0),1); return u*u*(3-2*u)
def cam(t):
    for (t0,c0),(t1,c1) in zip(CAM,CAM[1:]):
        if t0<=t<t1:
            u=ease((t-t0)/(t1-t0)); return tuple(a+(b-a)*u for a,b in zip(c0,c1))
    return CAM[-1][1]
def frame(img,c,drift=0):
    cx,cy,vw=c; vw*=1-drift; vh=vw*9/16
    cx=min(max(cx,vw/2),SW-vw/2); cy=min(max(cy,vh/2),SH-vh/2)
    s=OW/vw; M=np.float32([[s,0,OW/2-s*cx],[0,s,OH/2-s*cy]])
    return cv2.warpAffine(img,M,(OW,OH),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
# fondo de tarjeta: azul marino con degradado suave y línea dorada
yy,xx=np.mgrid[0:OH,0:OW]; g=np.clip(1-np.hypot((xx-OW*0.35)/OW,(yy-OH*0.4)/OH)*0.9,0,1)
NAVY=np.array([58,31,11],np.float32); CARD=(NAVY*(0.75+0.45*g[...,None])).clip(0,255).astype(np.uint8)
CARD[OH-14:OH-8,:]=(76,201,242)
def render_mode(m,img,t):
    if m=='card': return CARD
    return frame(img,cam(t))
# ---------- render de video
dec=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',f'{W}/in.mp4','-f','rawvideo','-pix_fmt','bgr24','-r',str(FPS),'-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p',f'{W}/mudo.mp4'],stdin=subprocess.PIPE)
fs=SW*SH*3; idx=0; last=None; hold=None; XF=0.4; nout=0
keepf=[(round(a*FPS),round(b*FPS)) for a,b in KEEP]
for _ in range(round(PRE*FPS)): enc.stdin.write(CARD.tobytes()); nout+=1
last=('card',CARD)
while True:
    buf=dec.stdout.read(fs)
    if len(buf)<fs: break
    img=np.frombuffer(buf,np.uint8).reshape(SH,SW,3); t=idx/FPS
    if any(a<=idx<b for a,b in keepf):
        m=mode(t); fr=render_mode(m,img,t); to=nout/FPS
        if last is not None and m!=last[0]: hold=(last[1],to)   # congela el último cuadro del modo anterior
        if hold is not None and to-hold[1]<XF:
            a=ease((to-hold[1])/XF); fr=cv2.addWeighted(hold[0],1-a,fr,a,0)
        enc.stdin.write(fr.tobytes()); nout+=1; last=(m,fr)
    idx+=1
# relleno final (fundido a azul) por si falta
while nout<round(TOT*FPS): enc.stdin.write(fr.tobytes()); nout+=1
enc.stdin.close(); enc.wait(); dec.wait()
# ---------- audio: mismos intervalos, fundidos de 10 ms
a,sr=sf.read(f'{W}/raw.wav'); F=int(0.010*sr); P=[]
for s,e in KEEP:
    x=a[int(s*sr):int(e*sr)].copy(); x[:F]*=np.linspace(0,1,F); x[-F:]*=np.linspace(1,0,F); P.append(x)
y=np.concatenate([np.zeros(int(PRE*sr))]+P); sf.write(f'{W}/voz.wav',y,sr,subtype='FLOAT')
# ---------- rótulos y tarjetas (ASS)
def ts(x): x=max(x,0); h=int(x//3600);m=int(x%3600//60);s=x%60;return f"{h}:{m:02d}:{s:05.2f}"
ev=[]
def head(t0,t1,paso,tit):
    a,b=s2o(t0)+0.3,s2o(t1)-0.2; wbox=max(len(paso)*17,len(tit)*24)+60
    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Caja,,0,0,0,,{{\\an7\\pos(40,34)\\fad(300,200)\\p1}}m 0 0 l {wbox} 0 {wbox} 118 0 118{{\\p0}}")
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Paso,,0,0,0,,{{\\an7\\pos(68,46)\\fad(300,200)}}{paso}")
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Titulo,,0,0,0,,{{\\an7\\pos(66,80)\\fad(300,200)}}{tit}")
def txt(t0,t1,style,x,y,s,extra=''):
    ev.append(f"Dialogue: 2,{ts(s2o(t0))},{ts(s2o(t1))},{style},,0,0,0,,{{\\an7\\pos({x},{y})\\fad(350,250){extra}}}{s}")
# portada sobre la cámara
def cov(a,b,style,x,y,s): ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},{style},,0,0,0,,{{\\an7\\pos({x},{y})\\fad(500,300)}}{s}")
cov(0.1,s2o(15.4),'CKick',160,330,'TUTORIAL · ONESOURCE')
cov(0.1,s2o(15.4),'CBig',156,390,'Cómo obtener y subir')
cov(0.1,s2o(15.4),'CGold',156,520,'tus códigos')
cov(0.3,s2o(15.4),'CSub',160,700,'Agent Number Setup · paso a paso')
# tarjeta 1
txt(15.6,24.2,'CKick',160,330,'ANTES DE EMPEZAR')
txt(15.6,24.2,'CBig',156,390,'Regístrate y espera')
txt(15.6,24.2,'CGold',156,520,'24 horas')
txt(16.4,24.2,'CSub',160,700,'Después de 24 horas ya puedes entrar a la plataforma para empezar a vender.')
head(24.3,36.75,'PASO 1 · ENTRA A ONESOURCE','Manage Enrollment Profile')
# tarjeta 2 y 3
txt(48.7,60.4,'CKick',160,330,'PASO 2 · EL PORTAL DE CÓDIGOS')
txt(48.7,60.4,'CBig',156,390,'Aquí subes el código')
txt(48.7,60.4,'CGold',156,520,'de cada producto')
txt(54.7,60.4,'CSub',160,700,'Muy importante hacer estos pasos.')
txt(60.8,86.2,'CKick',160,170,'¿CUÁNDO SE HACE?')
txt(67.5,86.2,'CMid',156,230,'Cada agente que entra a la organización debe hacerlo')
items=[(74.2,'1','Marlin te envía la bienvenida'),(77.1,'2','Te registras'),(78.4,'3','Esperas 24 horas'),(80.2,'4','Subes los códigos de tus productos')]
for k,(t0,nn,s) in enumerate(items):
    y0=390+k*120
    txt(t0,86.2,'CNum',170,y0,nn); txt(t0,86.2,'CItem',260,y0+6,s)
txt(83.3,86.2,'CGoldM',160,890,'¡Ese mismo día ya puedes vender!')
head(86.4,98.6,'PASO 3 · ABRE LA PESTAÑA','Agent Number Setup')
head(98.6,136.0,'PASO 4 · AGREGA TUS PRODUCTOS','Add Product → producto → código')
head(136.0,170.0,'EJEMPLO · EDITAR UN CÓDIGO','Accident Assure → código de accidente')
head(170.0,193.3,'PASO 5 · REVISA TU LISTA','Cada producto con su código')
head(193.3,217.3,'RECUERDA','¿Sale 000 o JIT? Asígnalo igual')
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caja,Inter,20,&H203A1F0B,&H203A1F0B,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Paso,Inter SemiBold,26,&H004CC9F2,&H004CC9F2,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,0,0,7,0,0,0,1
Style: Titulo,Inter Display ExtraBold,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: CKick,Inter SemiBold,34,&H004CC9F2,&H004CC9F2,&H00000000,&H64000000,0,0,0,0,100,100,4,0,1,0,2,7,0,0,0,1
Style: CBig,Inter Display Black,110,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: CBigS,Inter Display Black,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,0,4,7,0,0,0,1
Style: CGold,Inter Display Black,110,&H004CC9F2,&H004CC9F2,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: CGoldM,Inter Display Black,72,&H004CC9F2,&H004CC9F2,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: CSub,Inter,44,&H00E6E6E6,&H00E6E6E6,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: CMid,Inter Display ExtraBold,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: CNum,Inter Display Black,70,&H003A1F0B,&H003A1F0B,&H004CC9F2,&H00000000,0,0,0,0,100,100,0,0,3,14,0,7,0,0,0,1
Style: CItem,Inter SemiBold,56,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(f'{W}/rotulos.ass','w').write(hdr+"\n".join(ev)+"\n")
json.dump({'KEEP':KEEP,'TOT':TOT},open(f'{W}/keep.json','w'))
print('TOT',round(TOT,2),'frames',nout)
