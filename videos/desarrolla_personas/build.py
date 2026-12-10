# Reel "Desarrolla personas" (IMG_6086 + IMG_6091 + IMG_6094 en un solo video).
# Cortes de silencio en audio y video juntos (a cuadro), voz solo ganancia, zoom/alejamiento suave
# continuo centrado en la cara, título fijo arriba, subtítulos debajo del cuello, firma al final.
import os,sys,json,re,unicodedata,subprocess,numpy as np,cv2,soundfile as sf
W=sys.argv[1]; FPS=30; OW,OH=1080,1920
CLIPS=[(6086,[(0.00,13.60)],670),
       (6091,[(9.30,45.66),(46.55,81.00)],760),          # se quita el "construy... y" (corte en el silencio antes de "desarrolla")
       (6094,[(17.70,40.75),(66.30,70.50)],760)]         # cierre: toma limpia "si quieres entender..."
q=lambda t:round(t*FPS)/FPS
def keep_ranges(n,rngs):
    r=np.load(f'{W}/rms{n}.npy'); sp=r>-45; out=[]
    for a,b in rngs:
        cur=a; i=int(a*100); e=int(b*100)
        while i<e:
            if not sp[i]:
                j=i
                while j<e and not sp[j]: j+=1
                if j-i>=25:
                    c0,c1=i/100+0.09,j/100-0.09
                    if c0>cur: out.append((cur,c0)); cur=c1
                i=j
            else: i+=1
        out.append((cur,b))
    return [(q(a),q(b)) for a,b in out if q(b)-q(a)>=2/FPS]
PLAN=[];o=0
for n,rngs,fy in CLIPS:
    for a,b in keep_ranges(n,rngs): PLAN.append((n,a,b,o,fy)); o+=b-a
END=o; OUTRO=2.6; TOT=END+OUTRO
def s2o(n,t):
    for m,a,b,o0,_ in PLAN:
        if m==n and a-0.02<=t<=b+0.02: return o0+min(max(t-a,0),b-a)
    return None
def s2o_near(n,t,lo,hi):   # palabra que cae en un silencio recortado: se pega al tramo siguiente
    if not (lo-0.05<=t<=hi+0.05): return None
    best=None
    for m,a,b,o0,_ in PLAN:
        if m==n and a>=t and (best is None or a<best[0]): best=(a,o0)
    return best[1] if best else None
# ---------- video
SOLO=bool(os.environ.get('SOLO_TEXTO'))
nout=-1
if not SOLO:
    enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-',
       '-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p',f'{W}/mudo.mp4'],stdin=subprocess.PIPE)
    def zoom(t): return 1.06-0.06*np.cos(2*np.pi*t/11.0)        # 1.00 -> 1.12 -> 1.00 cada 11 s
    nout=0; last=None
    for n,rngs,fy in CLIPS:
        segs=[(a,b,o0) for m,a,b,o0,_ in PLAN if m==n]
        dec=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',f'{W}/IMG_{n}.mov','-vf',f'scale={OW}:{OH},fps={FPS}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
        fs=OW*OH*3; idx=0
        kf=[(round(a*FPS),round(b*FPS)) for a,b,_ in segs]
        while True:
            buf=dec.stdout.read(fs)
            if len(buf)<fs: break
            if any(a<=idx<b for a,b in kf):
                img=np.frombuffer(buf,np.uint8).reshape(OH,OW,3)
                z=zoom(nout/FPS); cx,cy=540,fy
                M=np.float32([[z,0,cx-z*cx],[0,z,cy-z*cy]])
                fr=cv2.warpAffine(img,M,(OW,OH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
                enc.stdin.write(fr.tobytes()); nout+=1; last=fr
            idx+=1
        dec.stdout.close(); dec.wait()
    # cierre: último cuadro desenfocado y oscurecido para la firma
    for k in range(round(OUTRO*FPS)):
        u=min(1,k/(0.5*FPS)); bl=cv2.GaussianBlur(last,(0,0),2+22*u)
        fr=(bl*(1-0.45*u)).astype(np.uint8); enc.stdin.write(fr.tobytes()); nout+=1
    enc.stdin.close(); enc.wait()

# ---------- audio (ganancia por clip a -16 LUFS aprox., sin otro proceso)
sr=48000; P=[]; F=int(0.012*sr)
for n,rngs,fy in CLIPS:
    a,_=sf.read(f'{W}/a{n}.wav')
    for m,x0,x1,_,_ in PLAN:
        if m!=n: continue
        x=a[int(x0*sr):int(x1*sr)].copy(); x[:F]*=np.linspace(0,1,F); x[-F:]*=np.linspace(1,0,F); P.append((n,x))
gains={}
for n,_,_ in CLIPS:
    y=np.concatenate([x for m,x in P if m==n]); sf.write(f'{W}/tmp.wav',y,sr)
    o_=subprocess.run(['ffmpeg','-nostdin','-i',f'{W}/tmp.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o_)[-1]); gains[n]=10**((-16-I)/20)
y=np.concatenate([x*gains[m] for m,x in P]+[np.zeros(int(OUTRO*sr))])
sf.write(f'{W}/voz.wav',y,sr,subtype='FLOAT')
# ---------- textos
norm=lambda s: unicodedata.normalize("NFD",re.sub(r"[^\wáéíóúñü]","",s.lower())).encode("ascii","ignore").decode()
FIX={"sig":"zig","siggler":"ziglar","six":"zig","ziegler":"ziglar","contriendo":"construyendo"}
KEY={"negocio","personas","gente","crecer","creces","crecimiento","solo","liderazgo","cultura","sistemas","acompañar","ayudar","implementar","zig","ziglar","desarrolla","capitulo"}
Wd=[]
rngs_of={n:r for n,r,_ in CLIPS}
SUBY={6086:1590,6091:1400,6094:1400}   # siempre debajo del cuello
for n,_,_ in CLIPS:
    for s in json.load(open(f'{W}/tr{n}.json')):
        for a,b,w in s['w']:
            w=w.strip(); t=s2o(n,a+0.03)
            if t is None: t=next((s2o_near(n,a,lo,hi) for lo,hi in rngs_of[n] if s2o_near(n,a,lo,hi) is not None),None)
            if t is None or norm(w) in ("construy",): continue
            k=norm(w)
            if k in FIX: w=re.sub(r"[\w]+",FIX[k],w,count=1)
            e=s2o(n,b) or t+0.3
            Wd.append(dict(w=w,s=t,e=e,y=SUBY[n]))
def ts(t): t=max(t,0); h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h}:{m:02d}:{s:05.2f}"
GOLD="&H4CC9F2&"; WHITE="&HFFFFFF&"; ev=[]
def dlg(l,a,b,st,tx): ev.append(f"Dialogue: {l},{ts(a)},{ts(b)},{st},,0,0,0,,{tx}")
# título fijo (dos niveles) arriba
dlg(5,0,END,"TSmall","{\\an2\\pos(540,236)\\fad(300,200)}nunca construyas un negocio")
dlg(3,0,END,"TBig",f"{{\\an8\\pos(540,232)\\fs96\\c{GOLD}\\3c{GOLD}\\bord7\\blur14\\alpha&HA8&\\fad(300,200)}}DESARROLLA PERSONAS")
dlg(4,0,END,"TBig",f"{{\\an8\\pos(540,232)\\fs96\\c{GOLD}\\fad(300,200)}}DESARROLLA PERSONAS")
# subtítulos (debajo del cuello)
chunks=[];cur=[]
for i,w in enumerate(Wd):
    cur.append(i); nxt=Wd[i+1]['w'] if i+1<len(Wd) else ''
    if w['w'][-1] in ",.?" or len(cur)==3 or (len(cur)==2 and nxt and len(nxt)<=2 and nxt[-1] not in ",.?"): chunks.append(cur);cur=[]
if cur: chunks.append(cur)
for k,c in enumerate(chunks):
    a=Wd[c[0]]['s']; b=min(Wd[c[-1]]['e']+0.25, Wd[chunks[k+1][0]]['s'] if k+1<len(chunks) else END)
    ws=[]
    for i in c:
        w=re.sub(r"[.,¿?]","",Wd[i]['w']).lower()
        ws.append(f"{{\\c{GOLD}\\b1}}{w}{{\\c{WHITE}\\b0}}" if norm(w) in KEY else w)
    dlg(0,a,b,"Sub","{\\an5\\pos(540,%d)}"%Wd[c[0]]["y"]+" ".join(ws))
# firma + CTA
s0=END+0.15
dlg(3,s0,TOT,"TBig",f"{{\\an8\\pos(540,700)\\fs150\\c{GOLD}\\3c{GOLD}\\bord7\\blur14\\alpha&HA8&\\fad(250,0)}}¡VAMOS\\NPOR TODO!")
dlg(4,s0,TOT,"TBig",f"{{\\an8\\pos(540,700)\\fs150\\c{GOLD}\\fad(250,0)}}¡VAMOS\\NPOR TODO!")
dlg(5,s0+0.6,TOT,"Firma","{\\an8\\pos(540,1090)\\fad(250,0)}Sammy García  ·  @sammygarcia")
dlg(2,s0+0.9,TOT,"CTA","{\\an5\\pos(540,1400)\\fad(300,0)}sígueme para el próximo capítulo")
hdr=open(sys.argv[2]).read().split("[Events]")[0]+"[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
open(f'{W}/edit.ass','w').write(hdr+"\n".join(ev)+"\n")
json.dump({'PLAN':PLAN,'END':END,'TOT':TOT},open(f'{W}/plan.json','w'))
print('END',round(END,2),'TOT',round(TOT,2),'frames',nout)
