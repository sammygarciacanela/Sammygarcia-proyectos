# Música de fondo estilo vlog (chill/lo-fi), composición original: piano eléctrico + bajo + batería suave.
# 92 bpm, progresión Imaj7 - vi7 - IVmaj7 - V7sus (Do mayor). Uso: python3 musica_vlog.py salida.mid segundos
import sys,mido
out,dur=sys.argv[1],float(sys.argv[2]); BPM=92; TPB=480
beat=60/BPM; bars=int(dur/(4*beat))+2
mid=mido.MidiFile(ticks_per_beat=TPB)
def track(ch,prog,name):
    t=mido.MidiTrack(); mid.tracks.append(t); t.append(mido.MetaMessage('track_name',name=name))
    if ch!=9: t.append(mido.Message('program_change',channel=ch,program=prog))
    return t
tempo=mid.tracks.append(mido.MidiTrack()) or mid.tracks[-1]; tempo.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM)))
EP=track(0,4,'epiano'); BS=track(1,33,'bajo'); DR=track(9,0,'bateria'); PD=track(2,89,'pad')
CH=[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,60,62,65]]   # Cmaj7, Am7, Fmaj7, G7sus
BASS=[36,33,29,31]
def ev(trk,events):   # events: (tick_abs, msg)
    events.sort(key=lambda e:e[0]); last=0
    for t,m in events: trk.append(m.copy(time=t-last)); last=t
e_ep=[];e_bs=[];e_dr=[];e_pd=[]
for b in range(bars):
    t0=b*4*TPB; c=CH[b%4]; bn=BASS[b%4]; intro=b<1
    # piano: acorde en 1 y en el "y" del 2 (síncopa suave)
    for on,ln,v in [(0,int(1.4*TPB),52),(int(2.5*TPB),int(1.3*TPB),46)]:
        for k,n in enumerate(c):
            e_ep.append((t0+on+k*12,mido.Message('note_on',channel=0,note=n,velocity=v-k*2)))
            e_ep.append((t0+on+ln,mido.Message('note_off',channel=0,note=n,velocity=0)))
    # pad largo
    for n in c[:3]:
        e_pd.append((t0,mido.Message('note_on',channel=2,note=n+12,velocity=28))); e_pd.append((t0+4*TPB-10,mido.Message('note_off',channel=2,note=n+12,velocity=0)))
    if intro: continue
    # bajo
    for on,n,ln in [(0,bn,int(1.5*TPB)),(int(2.5*TPB),bn,int(0.5*TPB)),(3*TPB,bn+7,int(0.9*TPB))]:
        e_bs.append((t0+on,mido.Message('note_on',channel=1,note=n,velocity=70))); e_bs.append((t0+on+ln,mido.Message('note_off',channel=1,note=n,velocity=0)))
    # batería: bombo 1 y 3-y, aro en 2 y 4, hi-hat en corcheas
    for i in range(8):
        tt=t0+i*TPB//2; e_dr.append((tt,mido.Message('note_on',channel=9,note=42,velocity=34 if i%2 else 44))); e_dr.append((tt+60,mido.Message('note_off',channel=9,note=42,velocity=0)))
    for on,n,v in [(0,36,62),(int(2.5*TPB),36,50),(TPB,37,48),(3*TPB,37,48)]:
        e_dr.append((t0+on,mido.Message('note_on',channel=9,note=n,velocity=v))); e_dr.append((t0+on+100,mido.Message('note_off',channel=9,note=n,velocity=0)))
# acorde final
tf=bars*4*TPB
for n in CH[0]:
    e_ep.append((tf,mido.Message('note_on',channel=0,note=n,velocity=50))); e_ep.append((tf+6*TPB,mido.Message('note_off',channel=0,note=n,velocity=0)))
for trk,e in [(EP,e_ep),(BS,e_bs),(DR,e_dr),(PD,e_pd)]: ev(trk,e)
mid.save(out); print('compases',bars)
