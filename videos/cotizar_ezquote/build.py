# Video "Cómo cotizar en WNbizlink (ezQuote)" (grabación de Zoom de Sammy).
# Mismo formato que el tutorial OneSource: 1920x1080, rótulo de paso arriba a la izquierda, cámara lenta
# sobre la pantalla, tarjetas de marca donde la pantalla está en blanco cargando.
# Cortes: silencios > 0.4 s se dejan en 0.3 s (audio y video juntos, a nivel de cuadro: sin desfase).
import sys,json,subprocess,numpy as np,cv2,soundfile as sf
W=sys.argv[1]; OUT=sys.argv[2]           # W: carpeta con in.mp4, raw.wav, rms.npy
FPS=25; SW,SH=1920,1440; OW,OH=1920,1080
# ---------- intervalos que se conservan (tiempo de origen)
BASE=[(13.80,397.00),(401.55,680.45)]   # sin el arranque fallido ni "una mujer embarazada... perdón"
r=np.load(f'{W}/rms.npy'); sp=r>-45
sil=[];i=0;n=len(sp)
while i<n:
    if not sp[i]:
        j=i
        while j<n and not sp[j]: j+=1
        if j-i>=40: sil.append((i/100,j/100))
        i=j
    else: i+=1
KEEP=[]
for a,b in BASE:
    cur=a
    for s,e in sil:
        if e<=a or s>=b: continue
        c0,c1=max(s,a)+0.15,min(e,b)-0.15
        if c1-c0>0.08 and c0>cur: KEEP.append((cur,c0)); cur=c1
    KEEP.append((cur,b))
q=lambda t:round(t*FPS)/FPS
KEEP=[(q(a),q(b)) for a,b in KEEP if q(b)>q(a)]
def s2o(t):
    o=0
    for a,b in KEEP:
        if t<a: return o
        if t<=b: return o+t-a
        o+=b-a
    return o
TOT=sum(b-a for a,b in KEEP)
# ---------- modo visual por tiempo de origen
MODES=[(0,'card'),(25.0,'scr'),(53.4,'card'),(84.0,'scr'),(245.0,'card'),(306.4,'scr'),(639.0,'card'),(668.0,'cam')]
def mode(t): return [m for s,m in MODES if t>=s][-1]
def B(x0,y0,w): return (x0+w/2,y0+w*9/32,w)          # caja 16:9 -> (cx,cy,ancho)
FULL=B(0,180,1920); FORM=B(230,330,1460); FORMW=B(150,300,1620); FORMH=B(230,600,1460); FORMC=B(200,360,1520)
GEN=B(240,600,1000); RID=B(900,480,900); GENH=B(230,820,1000); RIDH=B(900,560,900); GENC=B(200,640,1000); RIDC=B(900,520,900)
PICK=B(200,250,1400)
K=[(0,FULL),(84.0,FULL),(85.0,PICK),(95.6,PICK),(96.4,FORM),(122.0,FORM),(122.8,GEN),(138.6,GEN),(139.4,RID),(173.6,RID),(174.4,FORMW),
   (193.8,FORMW),(194.6,FULL),(306.4,FULL),(307.2,GENH),(335.8,GENH),(336.6,RIDH),(359.8,RIDH),(360.6,FORMH),(387.6,FORMH),(388.4,FULL),
   (501.6,FULL),(502.4,FORMC),(532.6,FORMC),(533.4,GENC),(556.6,GENC),(557.4,FULL),(584.0,FULL),(584.8,RIDC),(607.2,RIDC),(608.0,FULL),
   (668.0,(960,700,1680)),(681,(960,700,1600))]
CAM=K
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
    if m=='scr' and t<46.0:
        img=img.copy(); img[:, :960]=cv2.GaussianBlur(img[:, :960],(0,0),18)
    if m=='card': return CARD
    return frame(img,cam(t))
# ---------- render de video
dec=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',f'{W}/in.mp4','-f','rawvideo','-pix_fmt','bgr24','-r',str(FPS),'-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p',f'{W}/mudo.mp4'],stdin=subprocess.PIPE)
fs=SW*SH*3; idx=0; last=None; hold=None; XF=0.4; nout=0
keepf=[(round(a*FPS),round(b*FPS)) for a,b in KEEP]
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
y=np.concatenate(P); sf.write(f'{W}/voz.wav',y,sr,subtype='FLOAT')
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
# portada
txt(14.0,24.9,'CKick',160,330,'TUTORIAL · WNBIZLINK')
txt(14.0,24.9,'CBig',156,390,'Cómo cotizar')
txt(14.0,24.9,'CGold',156,520,'tus pólizas')
txt(17.0,24.9,'CSub',160,700,'Accidente · Hospital Indemnity · Critical Illness')
head(25.0,38.0,'PASO 1 · ENTRA A WNBIZLINK','Izquierda: tu oficina · Derecha: ventas')
head(38.0,53.4,'PASO 2 · ONESOURCE','Run a Quote')
txt(53.6,78.6,'CKick',160,330,'RUN A QUOTE')
txt(53.6,78.6,'CBig',156,390,'La plataforma')
txt(53.6,78.6,'CGold',156,520,'tarda unos segundos')
txt(63.2,78.6,'CSub',160,700,'Espera un momento mientras carga todo para cotizar.')
txt(78.9,83.8,'CKick',160,330,'IMPORTANTE')
txt(78.9,83.8,'CBig',156,390,'Cada póliza')
txt(78.9,83.8,'CGold',156,520,'se cotiza aparte')
head(84.0,96.0,'PASO 3 · ELIGE EL PRODUCTO','Pick Your Product')
head(96.0,122.0,'ACCIDENTE · WORKSITE / INDIVIDUAL','Siempre Individual')
head(122.0,139.0,'ACCIDENTE · DATOS','Estado · Prima mensual · Nivel 4 recomendado')
head(139.0,174.0,'ACCIDENTE · ENDOSOS','Médico adicional + Wellness')
head(174.0,194.0,'ACCIDENTE · PRECIO','Submit = rápido · Get PDF = cotización')
head(194.0,215.0,'OTRO PRODUCTO','Products, arriba a la derecha')
head(215.0,245.0,'HOSPITAL INDEMNITY','Paga por hospitalización')
txt(245.2,306.2,'CKick',160,170,'HOSPITAL INDEMNITY · IMPORTANTE')
txt(245.2,306.2,'CMid',156,230,'Período de espera de 30 días')
items=[(245.2,'1','No puede estar embarazada al comprarla'),(251.0,'2','Se activa 30 días después de la primera prima'),(277.0,'3','Ej.: compra el 9 de dic → desde el 10 de ene'),(286.6,'4','Embarazo dentro de los 30 días: no cubre')]
for k,(t0,nn,s) in enumerate(items):
    y0=390+k*120
    txt(t0,306.2,'CNum',170,y0,nn); txt(t0,306.2,'CItem',260,y0+6,s)
head(306.4,336.0,'HOSPITAL · DATOS','Individual · Estado · Mensual · Non-HSA')
head(336.0,360.0,'HOSPITAL · RIDER','Suplemento siempre incluido')
head(360.0,388.0,'HOSPITAL · DÍAS ADICIONALES','Niveles 1–4: +$100 diarios cada uno')
head(388.0,455.0,'HOSPITAL · PRECIO','18 a 85 años · Get PDF')
head(455.0,502.0,'HOSPITAL · NIVELES','Nivel 1 = $200 · Nivel 4 = $500 diarios')
head(502.0,533.0,'CRITICAL ILLNESS','Individual · Pago mensual')
head(533.0,557.0,'CRITICAL ILLNESS · COBERTURA','Cáncer · Corazón · Derrame: $5,000 a $100,000')
head(557.0,584.0,'CRITICAL ILLNESS · PRECIO','18 a 85 años · 30 días de espera')
head(584.0,639.0,'CRITICAL ILLNESS · MÁS BENEFICIOS','Cáncer, corazón, intensivo · Get PDF')
txt(639.2,667.8,'CKick',160,330,'¿POR QUÉ POR SEPARADO?')
txt(639.2,667.8,'CBig',156,390,'Cada póliza')
txt(639.2,667.8,'CGold',156,520,'se vende aparte')
txt(641.3,667.8,'CSub',160,700,'El cliente puede pagar cada una con un banco distinto.')
txt(653.9,667.8,'CSub',160,770,'Si cancela una, las otras siguen vigentes.')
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
