import subprocess,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cfg import SEG,END,TOT,SCENES
raw,ass,voice,music,out,work=sys.argv[1:7]
GRADE="eq=contrast=1.10:brightness=-0.035:saturation=0.95:gamma=0.96,huesaturation=saturation=-0.55:colors=y,colorbalance=rs=-0.04:gs=-0.01:bs=0.06:rh=0.03:bh=-0.03,vignette=angle=PI/4.6,unsharp=5:5:0.35"
def run(c): subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+c,check=True)
LV=open(f'{work}/vlist.txt','w'); LA=open(f'{work}/alist.txt','w')
for i,(a,b) in enumerate(SEG):
    d=b-a; last=i==len(SEG)-1
    extra=f",tpad=stop_mode=clone:stop_duration={TOT-END:.2f}" if last else ""
    if i==0:  # toma inicial a contraluz: aclarar el rostro, bajar el fondo quemado y dar contraste
        mk=os.path.join(os.path.dirname(os.path.abspath(__file__)),'mask_rostro.png')
        FX="split[o][b];[b]curves=all='0/0 0.25/0.34 0.55/0.63 1/1'[br];[o][br][mk]maskedmerge=planes=1,curves=all='0/0 0.12/0.08 0.55/0.52 0.85/0.76 1/0.92',eq=contrast=1.12:saturation=1.22,colorbalance=rm=0.03:gm=0.005:bm=-0.03:rh=0.02:bh=-0.02,hqdn3d=2:2:4:4,unsharp=5:5:0.5"
        run(['-ss',f'{a:.6f}','-t',f'{d:.6f}','-i',raw,'-loop','1','-i',mk,'-filter_complex',f'[1:v]format=gray,format=yuv420p[mk];[0:v]fps=30,format=yuv420p,{FX}[out]','-map','[out]','-an','-frames:v',str(round(d*30)),'-c:v','libx264','-preset','veryfast','-crf','12',f'{work}/s{i}.mp4'])
    else:
     run(['-ss',f'{a:.6f}','-t',f'{d:.6f}','-i',raw,'-an','-vf',f'fps=30{extra}','-frames:v',str(round(d*30)+(round((TOT-END)*30) if last else 0)),'-c:v','libx264','-preset','veryfast','-crf','12',f'{work}/s{i}.mp4'])
    run(['-ss',str(a),'-t',f'{d:.6f}','-i',voice,'-af',f'afade=t=in:d=0.012,afade=t=out:st={d-0.018:.3f}:d=0.018','-c:a','pcm_f32le',f'{work}/a{i}.wav'])
    LV.write(f"file 's{i}.mp4'\n"); LA.write(f"file 'a{i}.wav'\n")
LV.close(); LA.close()
run(['-f','concat','-safe','0','-i',f'{work}/vlist.txt','-c','copy',f'{work}/base.mp4'])
run(['-f','concat','-safe','0','-i',f'{work}/alist.txt','-c','copy',f'{work}/voice_cut.wav'])
# Zoom: cada tramo es un acercamiento/alejamiento lento; en los cortes dentro de la misma toma
# el encuadre cambia (1.00 <-> 1.08) para que el salto se vea intencional.
ZS=[];o=0;hi=False
for i,(a,b) in enumerate(SEG):
    d=b-a
    newscene=any(abs(a-s)<0.6 or (i>0 and SEG[i-1][1]<=s<=a) for s in SCENES)
    if i>0 and not newscene: hi=not hi
    z0=1.08 if hi else 1.00; z1=z0+0.035
    if i==len(SEG)-1 or i==len(SEG)-2: z0,z1=(1.10,1.15) if i==len(SEG)-2 else (1.15,1.17)
    ZS.append((o,o+d,z0,z1)); o+=d
ZS.append((END,TOT+1,1.17,1.20))
terms=[]
for a,b,z0,z1 in ZS:
    u=f"((t-{a:.3f})/{b-a:.3f})"
    terms.append(f"between(t,{a:.3f},{b:.3f}-0.0001)*({z0}+({z1-z0:.3f})*{u}*{u}*(3-2*{u}))")
Z="("+"+".join(terms)+")"
k=f"clip((T-{END:.3f})/0.6,0,1)"
vf=(f"[0:v]scale=w='2*trunc(1080*{Z}/2)':h='2*trunc(1920*{Z}/2)':eval=frame:flags=bicubic,"
    f"crop=1080:1920:x='(iw-1080)*0.5':y='(ih-1920)*0.40',{GRADE},split[a][b];"
    f"[b]gblur=sigma=18,eq=brightness=-0.12[bb];[a][bb]blend=all_expr='A*(1-{k})+B*{k}',ass={ass},format=yuv420p[v]")
# Música: el acorde final (compás 16 a 88 bpm = 43.636 s) cae en "¡TODO!" (END+0.97)
off=43.636-(END+0.97)
af=(f"[2:a]atrim=start={off:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
    f"volume='pow(10,(-10.5+if(lt(t,12),9-3*t/12,if(lt(t,24),6-4*(t-12)/12,2)))/20)':eval=frame,volume='if(lt(t,{END:.3f}),1,min(2.2,1+1.2*(t-{END:.3f})/0.9))':eval=frame,"
    f"afade=t=in:d=1.2,afade=t=out:st={TOT-1.6:.3f}:d=1.6,atrim=0:{TOT:.3f}[m];"
    f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={TOT:.3f}[vo];"
    f"[vo][m]amix=inputs=2:normalize=0:duration=first[aout]")
run(['-i',f'{work}/base.mp4','-i',f'{work}/voice_cut.wav','-i',music,'-filter_complex',vf+";"+af,'-map','[v]','-map','[aout]','-t',f'{TOT:.3f}',
  '-c:v','libx264','-preset','medium','-crf','19','-profile:v','high','-movflags','+faststart','-c:a','aac','-b:a','192k',out])
print('END',round(END,2),'TOT',round(TOT,2),'ZS',[(round(a,2),z0) for a,b,z0,z1 in ZS])
