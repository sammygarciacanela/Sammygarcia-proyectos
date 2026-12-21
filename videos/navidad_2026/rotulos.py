# Títulos del reel de Navidad: letras navideñas en cursiva roja (Great Vibes) + líneas en blanco con borde rojo.
import sys
out,TOT=sys.argv[1],float(sys.argv[2])
OFF=6.5  # página resumen al inicio
def ts(x): h=int(x//3600);m=int(x%3600//60);s=x%60;return f"{h}:{m:02d}:{s:05.2f}"
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cursiva,Great Vibes,150,&H00201AD0,&H00201AD0,&H00FFFFFF,&H70000000,0,0,0,0,100,100,0,0,1,4,4,5,40,40,0,1
Style: Linea,Inter Display Black,74,&H00FFFFFF,&H00FFFFFF,&H00201AB0,&H80000000,0,0,0,0,100,100,1,0,1,5,3,5,50,50,0,1
Style: Peq,Inter Display ExtraBold,46,&H00FFFFFF,&H00FFFFFF,&H00201AB0,&H80000000,0,0,0,0,100,100,1,0,1,4,2,5,50,50,0,1
Style: Firma,Inter Display ExtraBold,44,&H00FFFFFF,&H00FFFFFF,&H00201AB0,&H80000000,0,0,0,0,100,100,1,0,1,3,2,5,60,60,0,1
"""
F=TOT-3.4
ev=[f"Dialogue: 1,{ts(OFF+0.3)},{ts(OFF+5.2)},Cursiva,,0,0,0,,{{\\pos(540,230)\\fad(400,350)}}Regalos de Navidad",
    f"Dialogue: 1,{ts(OFF+0.8)},{ts(OFF+5.2)},Peq,,0,0,0,,{{\\pos(540,360)\\fad(300,350)}}a los",
    f"Dialogue: 1,{ts(OFF+0.9)},{ts(OFF+5.2)},Linea,,0,0,0,,{{\\pos(540,440)\\fad(300,350)}}TOP PRODUCERS",
    f"Dialogue: 1,{ts(OFF+1.1)},{ts(OFF+5.2)},Linea,,0,0,0,,{{\\pos(540,540)\\fad(300,350)}}MANAGERS {{\\fs112}}LAB",
    ]
for R,E in ((0.0,OFF),(TOT-6.5,TOT)):
  ev+=[f"Dialogue: 2,{ts(R+1.6)},{ts(E)},Cursiva,,0,0,0,,{{\\pos(540,815)\\fad(400,300)\\fs140}}Felicitaciones",
     f"Dialogue: 2,{ts(R+2.0)},{ts(E)},Linea,,0,0,0,,{{\\pos(540,915)\\fad(300,300)\\fs60}}TOP MANAGERS PRODUCERS",
     f"Dialogue: 2,{ts(R+2.2)},{ts(E)},Linea,,0,0,0,,{{\\pos(540,1010)\\fad(300,300)}}{{\\fs44}}de  {{\\fs112}}LAB",
     f"Dialogue: 2,{ts(R+2.8)},{ts(E)},Cursiva,,0,0,0,,{{\\pos(540,1105)\\fad(400,300)\\fs120}}¡Feliz\\h\\hNavidad!!",
     f"Dialogue: 2,{ts(R+3.2)},{ts(E)},Firma,,0,0,0,,{{\\pos(540,1882)\\fad(300,300)\\fs36}}Sammy García · @sammygarcia"]
NOMBRES=[(0.0,12.0,'Dayana Parra'),(12.0,25.0,'Rubén Mata'),(25.0,41.5,'Eleymar Longart'),(41.5,44.0,'Fabiana García'),
 (44.0,59.5,'Mariana Parra & Justin Matos'),(59.5,73.5,'Migdalia Pipia'),(73.5,90.5,'Nelly Olivares'),(90.5,103.5,'Lino & Yvez')]
for a,b,n in NOMBRES:  # a la altura de las rodillas, cursiva roja
    fs=140 if len(n)<18 else 108
    ev.append(f"Dialogue: 2,{ts(OFF+a+0.15)},{ts(OFF+b-0.1)},Cursiva,,0,0,0,,{{\\pos(540,1580)\\fad(300,250)\\fs{fs}}}{n.replace(' ','\\h\\h')}")
open(out,'w').write(hdr+"\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"+"\n".join(ev)+"\n")
