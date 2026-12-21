# Música navideña original (arreglo propio de "Jingle Bells", J. L. Pierpont 1857, dominio público).
# 120 bpm, 4/4, Sol mayor -> La mayor en el último coro. Uso: python3 musica_navidad.py salida.mid
import sys, mido
TPB=480; Q=TPB; E=Q//2; H=2*Q; W=4*Q; DQ=Q+E
N={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def p(s):
    o=int(s[-1]); return 12*(o+1)+N[s[:-1]]
CH=[('B4',Q),('B4',Q),('B4',H),('B4',Q),('B4',Q),('B4',H),('B4',Q),('D5',Q),('G4',DQ),('A4',E),('B4',W),
    ('C5',Q),('C5',Q),('C5',DQ),('C5',E),('C5',Q),('B4',Q),('B4',Q),('B4',E),('B4',E),('B4',Q),('A4',Q),('A4',Q),('B4',Q),('A4',H),('D5',H),
    ('B4',Q),('B4',Q),('B4',H),('B4',Q),('B4',Q),('B4',H),('B4',Q),('D5',Q),('G4',DQ),('A4',E),('B4',W),
    ('C5',Q),('C5',Q),('C5',DQ),('C5',E),('C5',Q),('B4',Q),('B4',Q),('B4',E),('B4',E),('D5',Q),('D5',Q),('C5',Q),('A4',Q),('G4',W)]
CHC=['G','G','G','G','C','G','A7','D7','G','G','G','G','C','G','D7','G']
VE=[('D4',Q),('B4',Q),('A4',Q),('G4',Q),('D4',3*Q),('D4',E),('D4',E),('D4',Q),('B4',Q),('A4',Q),('G4',Q),('E4',W),
    ('E4',Q),('C5',Q),('B4',Q),('A4',Q),('F#4',W),('D5',Q),('D5',Q),('C5',Q),('A4',Q),('B4',W),
    ('D4',Q),('B4',Q),('A4',Q),('G4',Q),('D4',W),('D4',Q),('B4',Q),('A4',Q),('G4',Q),('E4',3*Q),('E4',Q),
    ('E4',Q),('C5',Q),('B4',Q),('A4',Q),('D5',Q),('D5',Q),('D5',Q),('D5',Q),('E5',Q),('D5',Q),('C5',Q),('A4',Q),('G4',H),('D5',H)]
VEC=['G','G','G','C','C','D','D7','G','G','G','G','C','C','D7','D7','G']
CHORD={'G':[7,11,14],'C':[0,4,7],'D':[2,6,9],'D7':[2,6,9,12],'A7':[9,13,16,19]}
ROOT={'G':7,'C':0,'D':2,'D7':2,'A7':9}
# secciones: (tipo, transposición, intensidad)
SEC=[('intro',0,0),('verso',0,1),('coro',0,2),('coro',2,3),('outro',2,3)]
ev={i:[] for i in list(range(8))+[9]}  # canal -> (t, nota, vel, dur)
def add(ch,t,n,v,d): ev[ch].append((t,n,v,d))
t=0
for kind,tr,lev in SEC:
    if kind in('verso','coro'):
        mel=VE if kind=='verso' else CH; chs=VEC if kind=='verso' else CHC
        tt=t
        for n,d in mel:
            add(0,tt,p(n)+12+tr,96 if lev<3 else 104,int(d*0.92))         # glockenspiel
            if lev>=2: add(1,tt,p(n)+tr,70 if lev==2 else 84,int(d*0.95)) # flauta doblando
            tt+=d
        bars=chs
    else:
        bars=['G','C','G','D7','D7'] if kind=='intro' else ['G','C','G','G','G']
        if kind=='outro':
            for k,(n,d) in enumerate([('D5',Q),('B4',Q),('G4',Q),('D5',Q),('G5',W)]):
                add(0,t+k*Q,p(n)+12+tr,100,d)
    for b,c in enumerate(bars):
        bt=t+b*W; r=ROOT[c]+tr
        last=(kind=='outro' and b==len(bars)-1)
        # bajo: tónica y quinta en 1 y 3
        add(2,bt,36+r%12,92,int(Q*0.9)); 
        if not last: add(2,bt+H,36+(r+7)%12 if (r+7)%12>r%12 else 36+(r+7)%12,86,int(Q*0.9))
        # piano: acordes en 2 y 4 (y corcheas sincopadas en los coros)
        for off in ([Q,3*Q] if lev<2 else [Q,3*Q,3*Q+E]):
            if last and off>0: continue
            for iv in CHORD[c]: add(3,bt+off,60+(iv+tr),62 if lev<2 else 72,int(E*0.9))
        # cuerdas sostenidas
        for iv in CHORD[c][:3]: add(4,bt,48+(iv+tr),40+8*lev,W-20)
        # percusión (canal 9): cascabeles en corcheas, pandereta en 2 y 4, bombo en 1 y 3
        for k in range(8):
            if last and k>0: break
            add(9,bt+k*E,83,(78 if k%2==0 else 58)+6*min(lev,2),E)
        if lev>=1 and not last:
            add(9,bt+Q,54,70,E); add(9,bt+3*Q,54,70,E)
            add(9,bt,36,80+6*lev,E); add(9,bt+H,36,72+6*lev,E)
        if lev>=2 and not last: add(9,bt+Q,38,50,E); add(9,bt+3*Q,38,56,E)
    t+=len(bars)*W
mid=mido.MidiFile(ticks_per_beat=TPB); PROG={0:9,1:73,2:32,3:0,4:48}
for ch in list(ev):
    if not ev[ch] and ch!=9: continue
for ch,prog in list(PROG.items())+[(9,None)]:
    tr=mido.MidiTrack(); mid.tracks.append(tr)
    if ch==0: tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(120)))
    if prog is not None: tr.append(mido.Message('program_change',channel=ch,program=prog,time=0))
    tr.append(mido.Message('control_change',channel=ch,control=91,value=50,time=0))
    msgs=[]
    for t0,n,v,d in ev[ch]:
        msgs.append((t0,1,mido.Message('note_on',channel=ch,note=n,velocity=v))); msgs.append((t0+d,0,mido.Message('note_off',channel=ch,note=n,velocity=0)))
    msgs.sort(key=lambda x:(x[0],x[1])); last=0
    for t0,_,m in msgs: m.time=t0-last; last=t0; tr.append(m)
mid.save(sys.argv[1]); print('segundos', t/TPB/2)
