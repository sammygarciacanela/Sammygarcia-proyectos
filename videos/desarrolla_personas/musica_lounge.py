# Música de fondo "lounge / chill house" de lobby: 120 bpm, Re mayor, IV-V-iii-vi (Gmaj7 A6 F#m7 Bm7).
# Composición original. Energía creciente: cada 8 compases entra una capa nueva.
# Uso: python3 musica_lounge.py salida.mid segundos
import sys,mido
out,dur=sys.argv[1],float(sys.argv[2]); BPM=120; TPB=480; Q=TPB; E=TPB//2; S=TPB//4
bars=int(dur/(4*60/BPM))+1
mid=mido.MidiFile(ticks_per_beat=TPB)
t0trk=mido.MidiTrack(); mid.tracks.append(t0trk); t0trk.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM)))
INS={0:4,1:38,2:11,3:48,4:81}   # piano eléctrico, bajo synth, vibráfono (arpegio), cuerdas, lead suave
EV={k:[] for k in list(INS)+[9]}
def note(ch,t,n,ln,v): EV[ch].append((t,mido.Message('note_on',channel=ch,note=n,velocity=max(1,min(127,v))))); EV[ch].append((t+ln,mido.Message('note_off',channel=ch,note=n,velocity=0)))
CH=[[55,59,62,66],[57,61,64,66],[54,57,61,64],[59,62,66,69]]   # Gmaj7, A6, F#m7, Bm7(alto)
RT=[43,45,42,47]
MEL=[(0,74,E*3),(E*3,76,E),(Q*2,78,Q),(Q*3,76,E),(Q*3+E,74,E)]       # motivo de 1 compás
for b in range(bars):
    t=b*4*Q; c=CH[b%4]; r=RT[b%4]; sec=b//8; up=min(sec,4)*4   # sección 0..4
    # piano eléctrico: acordes sincopados (house)
    for on,ln in [(0,E+S),(Q+E,E),(Q*2+E,E+S),(Q*3+E,S*3)]:
        for k,n in enumerate(c): note(0,t+on+k*6,n,ln,50+up-k*3)
    # cuerdas: colchón
    if sec>=1:
        for n in c[:3]: note(3,t,n-12,4*Q-20,30+up)
    # bombo a negras, palmas en 2 y 4, hi-hat abierto en contratiempo, shaker en semicorcheas
    if sec>=1 or b%8>=6:
        for i in range(4): note(9,t+i*Q,36,90,72+up)
        for i in range(4): note(9,t+i*Q+E,46,100,38+up)
    if sec>=2:
        for i in (1,3): note(9,t+i*Q,39,80,52+up)
        for i in range(16): note(9,t+i*S,70,40,22+(8 if i%2==0 else 0)+up)
    elif sec==0:
        for i in range(8): note(9,t+i*E,42,60,30)
    # bajo con groove (raíz y octava)
    if sec>=1:
        for on,n,ln in [(0,r,E),(E,r+12,S),(Q+E,r,E),(Q*2+E,r+12,S),(Q*3,r,E),(Q*3+E,r+7,E)]: note(1,t+on,n,ln,82+up)
    # arpegio brillante en semicorcheas
    if sec>=2:
        pat=[0,1,2,3,2,1,2,3]
        for i in range(16): note(2,t+i*S,c[pat[i%8]]+12,S-10,40+up+(10 if i%4==0 else 0))
    # melodía ganadora
    if sec>=3:
        tr=[0,2,-1,4][b%4]
        for on,n,ln in MEL: note(4,t+on,n+tr,ln,58+up)
# cierre: acorde de Re mayor
tf=bars*4*Q
for n in [50,57,62,66,69]: note(0,tf,n,6*Q,60)
note(1,tf,38,4*Q,80); note(9,tf,49,200,70)
for ch,ev in EV.items():
    trk=mido.MidiTrack(); mid.tracks.append(trk)
    if ch!=9: trk.append(mido.Message('program_change',channel=ch,program=INS[ch]))
    ev.sort(key=lambda e:(e[0],e[1].type=='note_on')); last=0
    for tt,m in ev: trk.append(m.copy(time=tt-last)); last=tt
mid.save(out); print('compases',bars)
