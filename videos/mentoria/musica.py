# Pieza orquestal original: meditación -> crecimiento -> exaltación. 80 bpm, 4/4 (1 compás = 3 s)
import mido, sys
from mido import Message, MidiFile, MidiTrack, MetaMessage
TPB=480; BAR=TPB*4
mf=MidiFile(ticks_per_beat=TPB)
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def n(s):  # 'F#4' -> midi
    p=N[s[0]]; i=1
    if s[1]=='#': p+=1; i=2
    elif s[1]=='b': p-=1; i=2
    return 12*(int(s[i:])+1)+p
CH={'D':['D3','A3','D4','F#4'],'Bm':['B2','F#3','B3','D4'],'G':['G2','D3','B3','D4'],'A':['A2','E3','A3','C#4'],
    'F#m':['F#2','C#3','A3','C#4'],'Em':['E2','B2','G3','B3'],'Dsus':['D3','A3','D4','G4']}
PROG=['D','Bm','G','A', 'D','F#m','G','A', 'Bm','G','D','A', 'G','A','Bm','G', 'D','D']
NB=len(PROG)
track_ev={}
def add(name,prog,ch,events,cc=None):
    """events: (tick_on, dur, note, vel)"""
    raw=[]
    for t,d,no,v in events: raw+= [(t,1,Message('note_on',channel=ch,note=no,velocity=v)),(t+d,0,Message('note_off',channel=ch,note=no,velocity=0))]
    for t,c,val in (cc or []): raw.append((t,0,Message('control_change',channel=ch,control=c,value=val)))
    raw.sort(key=lambda x:(x[0],x[1]))
    tr=MidiTrack(); tr.append(MetaMessage('track_name',name=name)); tr.append(Message('program_change',channel=ch,program=prog))
    tr.append(Message('control_change',channel=ch,control=91,value=110))  # reverb
    last=0
    for t,_,m in raw: tr.append(m.copy(time=t-last)); last=t
    mf.tracks.append(tr)
def ramp(c,pts):  # lineal entre puntos (bar, valor)
    out=[]
    for (b0,v0),(b1,v1) in zip(pts,pts[1:]):
        steps=int((b1-b0)*16)
        for k in range(steps): out.append((int((b0+(b1-b0)*k/steps)*BAR),c,int(v0+(v1-v0)*k/steps)))
    out.append((int(pts[-1][0]*BAR),c,pts[-1][1])); return out
meta=MidiTrack(); meta.append(MetaMessage('set_tempo',tempo=mido.bpm2tempo(88))); mf.tracks.append(meta)
# Cuerdas (pad) todo el tiempo, crescendo por expresión
ev=[]
for b,c in enumerate(PROG):
    notes=CH[c] if b<NB-1 else CH['D']
    for x in notes: ev.append((b*BAR, BAR-10 if b<NB-1 else BAR*1, n(x), 70))
add('strings',49,0,ev,ramp(11,[(0,52),(3,62),(8,85),(12,110),(14,124),(16,127),(17,70),(18,0)]))
# Violines altos (aparecen en la exaltación)
ev=[]
for b in range(8,NB):
    c=PROG[b]; top=n(CH[c][-1])+12
    ev.append((b*BAR,BAR-10,top,72)); ev.append((b*BAR,BAR-10,top+7 if c in('D','G','A') else top+3,60))
add('violins',48,1,ev,ramp(11,[(8,40),(12,95),(14,120),(16,127),(17,60),(18,0)]))
# Bajos
ev=[(b*BAR,BAR-10,n(CH[c][0])-12,80) for b,c in enumerate(PROG) if b>=4]
add('basses',43,2,ev,ramp(11,[(4,50),(8,85),(14,120),(17,70),(18,0)]))
# Piano: arpegio meditativo en corcheas, se mantiene hasta el clímax
ev=[]
for b,c in enumerate(PROG[:16]):
    tones=[n(x)+12 for x in CH[c][1:]]+[n(CH[c][1])+24]
    patt=[0,1,2,3,2,1,2,3]
    for k,p in enumerate(patt):
        v=48 if b<4 else (58 if b<12 else 64)
        ev.append((b*BAR+k*TPB//2,TPB,tones[p],v-(6 if k%2 else 0)))
ev.append((16*BAR,BAR*2,n('D5'),60)); ev.append((16*BAR,BAR*2,n('A4'),55)); ev.append((16*BAR,BAR*2,n('D4'),55))
add('piano',0,3,ev)
# Coro "aah"
ev=[]
for b,c in enumerate(PROG):
    if b<2: continue
    for x in CH[c][1:]: ev.append((b*BAR,BAR-10,n(x)+12,60))
add('choir',52,4,ev,ramp(11,[(2,35),(8,60),(12,90),(14,115),(16,120),(17,60),(18,0)]))
# Melodía de cornos (desde el compás 4) y trompetas en la exaltación
mel=[(4,0,2,'F#4'),(4,2,1,'E4'),(4,3,1,'D4'),(5,0,4,'C#4'),(6,0,2,'D4'),(6,2,2,'B3'),(7,0,4,'C#4'),
     (8,0,2,'F#4'),(8,2,1,'G4'),(8,3,1,'A4'),(9,0,4,'B4'),(10,0,2,'A4'),(10,2,2,'F#4'),(11,0,4,'E4'),
     (12,0,2,'D4'),(12,2,1,'E4'),(12,3,1,'F#4'),(13,0,2,'G4'),(13,2,2,'A4'),(14,0,3,'B4'),(14,3,1,'C#5'),(15,0,2,'D5'),(15,2,2,'B4'),(16,0,8,'A4')]
ev=[(b*BAR+bt*TPB,d*TPB-20,n(x),78) for b,bt,d,x in mel]
add('horns',60,5,ev,ramp(11,[(4,60),(8,85),(12,110),(14,125),(17,90),(18,0)]))
ev=[(b*BAR+bt*TPB,d*TPB-20,n(x)+12,82) for b,bt,d,x in mel if b>=12]
ev+=[(16*BAR,8*TPB,n('D5'),80),(16*BAR,8*TPB,n('F#5'),76)]
add('brass',61,6,ev,ramp(11,[(12,70),(14,110),(16,124),(17,80),(18,0)]))
# Timbales: redobles suaves en transiciones, golpes en la exaltación
ev=[]
for b in (3,7,11):
    for k in range(16): ev.append((b*BAR+2*TPB+k*TPB//8,TPB//8,n('A2') if b!=11 else n('A2'),30+k*4))
for b in range(12,16):
    ev.append((b*BAR,TPB,n('D2') if PROG[b] in('D','Bm','G') else n('A2'),100)); ev.append((b*BAR+2*TPB,TPB,n('D2'),80))
for k in range(24): ev.append((15*BAR+2*TPB+k*TPB//12,TPB//12,n('A2'),50+k*3))
ev.append((16*BAR,TPB*2,n('D2'),120))
mf.tracks.append(MidiTrack())
add('timpani',47,7,ev)
mf.save(sys.argv[1])
