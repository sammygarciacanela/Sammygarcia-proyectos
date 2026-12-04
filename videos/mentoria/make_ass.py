import json,re,sys,unicodedata
words=json.load(open(sys.argv[1])); out=sys.argv[2]
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cfg import SEG,END,TOT,s2o,scene_out
# Sammy dijo "in..." y se corrigió: se corta el "in" y queda "dependiente"
for s in words:
    for w in s['words']:
        if w['w'].strip()=='independiente.': w['w']=' dependiente.'; w['s']=23.84
W=[]
for s in words:
    for w in s['words']:
        a=s2o(w['s']); b=s2o(w['e'])
        if a is not None: W.append(dict(w=w['w'].strip(),s=a,e=b if b is not None else a+0.3))
def ts(t):
    t=max(t,0); h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h}:{m:02d}:{s:05.2f}"
norm=lambda s: unicodedata.normalize("NFD",re.sub(r"[^\wáéíóúñü]","",s.lower())).encode("ascii","ignore").decode()
GOLD="&H4CC9F2&"; WHITE="&HFFFFFF&"
KEY={"mentor","mentores","mentoria","crecimiento","experiencia","vision","madurez","errores"}
def T(word,after=0):
    for w in W:
        if w['s']>=after-0.01 and norm(w['w'])==norm(word): return w['s']
    raise ValueError(word)
ev=[]
def dlg(layer,a,b,style,text): ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},{style},,0,0,0,,{text}")
def reveal(wt,t0,alpha_on="&H00&"):
    return " ".join(f"{{\\alpha&HFF&\\t({max(0,int((t-t0)*1000))},{max(0,int((t-t0)*1000))+140},\\alpha{alpha_on})}}{w}" for w,t in wt)
def fit(lines,size):
    n=max(len(" ".join(w for w,_ in L)) for L in lines); return min(size,int(940/(0.63*n)))
def title(a,b,small,big,y=330,size=118):
    if big and not isinstance(big[0],list): big=[big]
    fs=fit(big,size)
    if small: dlg(5,a,b,"TSmall",f"{{\\an2\\pos(540,{y+6})}}"+reveal(small,a))
    body=lambda al: "\\N".join(reveal(L,a,al) for L in big)
    dlg(3,a,b,"TBig",f"{{\\an8\\pos(540,{y})\\fs{fs}\\c{GOLD}\\3c{GOLD}\\bord7\\blur14}}"+body("&HA8&"))
    dlg(4,a,b,"TBig",f"{{\\an8\\pos(540,{y})\\fs{fs}\\c{GOLD}}}"+body("&H00&"))
    return y+len(big)*fs*1.21
hidden=[]
# 1 HOOK
a,b=0.0,4.25
title(a,b,[("¿por",T("por")),("qué",T("qué")),("unos",T("unas")),("logran",T("logran"))],
      [[("10",T("diez")),("AÑOS",T("años"))],[("Y",T("y")),("OTROS",T("otras")),("EN",T("en",T("otras"))),("2?",T("dos?"))]]); hidden.append((a,b))
# 2 MENTORES
t=T("otra"); a,b=t-0.05,scene_out(1)
title(a,b,[("la",t),("diferencia:",T("tiene"))],[("MENTORES",T("mentores."))],size=140); hidden.append((a,b))
# 3 ACELERAR
t=T("acelerar"); a,b=t-0.1,scene_out(3)
title(a,b,[("un",a),("mentor",a+0.1),("te",a+0.2),("ayuda",a+0.3),("a",a+0.35)],[[("ACELERAR",t)],[("TU",T("tu",t)),("CRECIMIENTO",T("crecimiento."))]]); hidden.append((a,b))
# 4 MÁS LEJOS
t=T("ayudarte"); a,b=t-0.05,T("la",T("lejos."))-0.02
title(a,b,[("te",t),("ayuda",t),("a",T("a",t)),("llegar",T("llegar"))],[("MÁS",T("más")),("LEJOS",T("lejos."))],size=140); hidden.append((a,b))
# 5 MENTORÍA AHORRA
t=T("mentoría"); a,b=t-0.1,scene_out(5)
title(a,b,[("la",T("la",t-0.3)),("mentoría",t)],[[("TE",T("te",t)),("AHORRA",T("ahorrar"))],[("AÑOS",T("éstos."))]],size=130); hidden.append((a,b))
# 6 VISIÓN Y MADUREZ
tn=T("no",T("buscar")); a,b=tn-0.1,END
title(a,b,[("no",tn),("es",T("es",tn)),("debilidad",T("debilidad,"))],[[("ES",T("es",T("debilidad,"))),("VISIÓN",T("visión"))],[("Y",T("y",T("visión"))),("MADUREZ",T("madurez."))]],size=130); hidden.append((a,b))
# 7 Firma + CTA (pilar VALOR)
s0=END+0.2
yb=title(s0,TOT,None,[[("¡VAMOS",s0)],[("POR",s0+0.4),("TODO!",END+0.97)]],y=560,size=150)
dlg(5,s0+1.3,TOT,"Firma",f"{{\\an8\\pos(540,{int(yb)+24})\\fad(250,0)}}Sammy García  ·  @sammygarcia")
dlg(2,s0+1.6,TOT,"CTA","{\\an5\\pos(540,1340)\\fad(300,0)}compártelo con alguien que necesita un mentor")
hidden.append((END,TOT))
# Subtítulos
def inhidden(t): return any(a-0.05<=t<b for a,b in hidden)
chunks=[];cur=[]
for i,w in enumerate(W):
    cur.append(i)
    nxt=W[i+1]['w'] if i+1<len(W) else ''
    if w['w'][-1] in ",.?" or len(cur)==3 or (len(cur)==2 and nxt and len(nxt)<=2 and nxt[-1] not in ",.?"): chunks.append(cur);cur=[]
if cur: chunks.append(cur)
for n,c in enumerate(chunks):
    a=W[c[0]]['s']; b=min(W[c[-1]]['e']+0.25, W[chunks[n+1][0]]['s'] if n+1<len(chunks) else W[c[-1]]['e']+0.4)
    if inhidden(a) or inhidden((a+b)/2): continue
    b=min(b,min([h[0] for h in hidden if h[0]>a]+[99]))
    ws=[]
    for i in c:
        w=re.sub(r"[.,¿?]","",W[i]['w']).lower()
        ws.append(f"{{\\c{GOLD}\\b1}}{w}{{\\c{WHITE}\\b0}}" if norm(w) in KEY else w)
    dlg(0,a,b,"Sub","{\\an5\\pos(540,1510)}"+" ".join(ws))
hdr=open(sys.argv[3]).read().split("[Events]")[0]+"[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
open(out,"w").write(hdr+"\n".join(ev)+"\n"); print(len(ev),"eventos")
