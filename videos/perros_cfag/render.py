import sys,json,subprocess
vid,pos,ass,out=sys.argv[1:5]
P=json.load(open(pos)); FPS=30; N=len(P['Sammy']); DUR=15.358
SIZE={'Sammy':66,'Rubén':66,'María José':74,'Alonso':74,'Jimmy':96,'Don Luis':84}
OFF={}
def ts(t): h=int(t//3600);m=int(t%3600//60);s=t%60;return f"{h}:{m:02d}:{s:05.2f}"
ev=[]
import numpy as np
def ancho(nm): return 0.58*SIZE[nm]*len(nm)
for a_,b_ in (('Sammy','Rubén'),('María José','Alonso')):
    A=np.array(P[a_]);B=np.array(P[b_]); need=(ancho(a_)+ancho(b_))/2+14
    gap=B[:,0]-A[:,0]; push=np.clip(need-gap,0,None)/2
    if np.any(push>0):
        k=9; push=np.convolve(np.pad(push,(k//2,k//2),mode='edge'),np.ones(k)/k,'valid')
    A[:,0]-=push;B[:,0]+=push; P[a_]=A.tolist();P[b_]=B.tolist()
ev.append(f"Dialogue: 2,{ts(0)},{ts(DUR)},CFAG,,0,0,0,,{{\\an8\\pos(660,45)\\3c&H3A1F0B&\\bord9\\blur2}}CFAG")
for nm,pts in P.items():
    dx,dy=OFF.get(nm,(0,0))
    for f in range(N):
        a=f/FPS; b=(f+1)/FPS if f<N-1 else DUR
        x,y=pts[f]; hw=ancho(nm)/2+12; x=min(max(x,hw),1320-hw)   # que no se salga del cuadro
        ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Nombre,,0,0,0,,{{\\an5\\pos({x+dx:.0f},{y+dy:.0f})\\fs{SIZE[nm]}}}{nm}")
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1320
PlayResY: 1746
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Nombre,Inter Display Black,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,6,3,5,10,10,10,1
Style: CFAG,Inter Display Black,180,&H004CC9F2,&H004CC9F2,&H003A1F0B,&H96000000,0,0,0,0,100,100,6,0,1,9,4,8,10,10,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(ass,'w').write(hdr+"\n".join(ev)+"\n")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',vid,'-vf',f'ass={ass}','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
