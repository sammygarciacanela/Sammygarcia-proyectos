# Títulos del reel de Navidad: letras navideñas en cursiva roja (Great Vibes) + líneas en blanco con borde rojo.
import sys
out,TOT=sys.argv[1],float(sys.argv[2])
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
ev=[f"Dialogue: 1,{ts(0.3)},{ts(5.2)},Cursiva,,0,0,0,,{{\\pos(540,230)\\fad(400,350)}}Regalos de Navidad",
    f"Dialogue: 1,{ts(0.8)},{ts(5.2)},Peq,,0,0,0,,{{\\pos(540,360)\\fad(300,350)}}a los",
    f"Dialogue: 1,{ts(0.9)},{ts(5.2)},Linea,,0,0,0,,{{\\pos(540,440)\\fad(300,350)}}TOP PRODUCERS",
    f"Dialogue: 1,{ts(1.1)},{ts(5.2)},Linea,,0,0,0,,{{\\pos(540,530)\\fad(300,350)}}MANAGERS LAB",
    f"Dialogue: 1,{ts(F)},{ts(TOT)},Cursiva,,0,0,0,,{{\\pos(540,860)\\fad(400,400)\\fs190}}¡Feliz Navidad!",
    f"Dialogue: 1,{ts(F+0.5)},{ts(TOT)},Firma,,0,0,0,,{{\\pos(540,1060)\\fad(300,400)}}Sammy García · @sammygarcia"]
open(out,'w').write(hdr+"\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"+"\n".join(ev)+"\n")
