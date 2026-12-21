# Títulos del reel de Navidad (estilo de marca: línea pequeña blanca + línea grande dorada con brillo).
import sys
out,TOT=sys.argv[1],float(sys.argv[2])
hdr=open(sys.argv[3]).read().split('[Events]')[0]
def ts(x): h=int(x//3600);m=int(x%3600//60);s=x%60;return f"{h}:{m:02d}:{s:05.2f}"
F=TOT-3.4
ev=[f"Dialogue: 1,{ts(0.4)},{ts(3.8)},TSmall,,0,0,0,,{{\\pos(540,190)\\fad(250,300)}}navidad 2026",
    f"Dialogue: 1,{ts(0.6)},{ts(3.8)},TBig,,0,0,0,,{{\\pos(540,290)\\fad(300,300)\\blur3}}GRACIAS, EQUIPO",
    f"Dialogue: 2,{ts(0.6)},{ts(3.8)},TBig,,0,0,0,,{{\\pos(540,290)\\fad(300,300)}}GRACIAS, EQUIPO",
    f"Dialogue: 1,{ts(F)},{ts(TOT)},TBig,,0,0,0,,{{\\pos(540,880)\\fad(350,400)\\blur3\\fs120}}¡FELIZ\\NNAVIDAD!",
    f"Dialogue: 2,{ts(F)},{ts(TOT)},TBig,,0,0,0,,{{\\pos(540,880)\\fad(350,400)\\fs120}}¡FELIZ\\NNAVIDAD!",
    f"Dialogue: 2,{ts(F+0.5)},{ts(TOT)},Firma,,0,0,0,,{{\\pos(540,1130)\\fad(300,400)}}Sammy García · @sammygarcia"]
open(out,'w').write(hdr+"[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"+"\n".join(ev)+"\n")
