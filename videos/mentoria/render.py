import subprocess,sys
raw,ass,voice,music,out,work=sys.argv[1:7]
SEG=[(0.00,4.20),(4.48,12.95),(13.28,16.12),(16.84,20.86),(21.00,38.74),(39.44,42.10)]
END=39.93; TOT=43.8
GRADE="eq=contrast=1.10:brightness=-0.035:saturation=0.95:gamma=0.96,huesaturation=saturation=-0.55:colors=y,colorbalance=rs=-0.04:gs=-0.01:bs=0.06:rh=0.03:bh=-0.03,vignette=angle=PI/4.6,unsharp=5:5:0.35"
L=open(f'{work}/vlist.txt','w')
for i,(a,b) in enumerate(SEG):
    extra=f",tpad=stop_mode=clone:stop_duration={TOT-END:.2f}" if i==len(SEG)-1 else ""
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-t',f'{b-a:.3f}','-i',raw,'-an','-vf',f'fps=30{extra}',
        '-c:v','libx264','-preset','veryfast','-crf','12',f'{work}/s{i}.mp4'],check=True)
    L.write(f"file 's{i}.mp4'\n")
L.close()
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',f'{work}/vlist.txt','-c','copy',f'{work}/base.mp4'],check=True)
# Zoom lento por escena (inicio, fin, z0, z1)
ZS=[(0,8.02,1.00,1.10),(8.02,12.67,1.10,1.03),(12.67,19.53,1.02,1.12),(19.53,27.06,1.12,1.03),(27.06,32.86,1.03,1.11),(32.86,END,1.04,1.15),(END,TOT+1,1.15,1.19)]
terms=[]
for a,b,z0,z1 in ZS:
    u=f"((t-{a})/{b-a:.3f})"
    terms.append(f"between(t,{a},{b}-0.0001)*({z0}+({z1-z0:.3f})*{u}*{u}*(3-2*{u}))")
Z="("+"+".join(terms)+")"
k=f"clip((T-{END})/0.6,0,1)"
vf=(f"[0:v]scale=w='2*trunc(1080*{Z}/2)':h='2*trunc(1920*{Z}/2)':eval=frame:flags=bicubic,"
    f"crop=1080:1920:x='(iw-1080)*0.5':y='(ih-1920)*0.40',{GRADE},split[a][b];"
    f"[b]gblur=sigma=18,eq=brightness=-0.12[bb];[a][bb]blend=all_expr='A*(1-{k})+B*{k}',ass={ass},format=yuv420p[v]")
# Música: arranca en el compás 2 (2.727 s), nivel fijo bajo la voz; sube tras la última frase y se apaga al final
af=(f"[2:a]atrim=start=2.727,asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
    f"volume=-14dB,volume='if(lt(t,{END}),1,min(2.2,1+1.2*(t-{END})/0.9))':eval=frame,"
    f"afade=t=in:d=1.2,afade=t=out:st={TOT-1.6}:d=1.6,atrim=0:{TOT}[m];"
    f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={TOT}[vo];"
    f"[vo][m]amix=inputs=2:normalize=0:duration=first[aout]")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',f'{work}/base.mp4','-i',voice,'-i',music,
  '-filter_complex',vf+";"+af,'-map','[v]','-map','[aout]','-t',str(TOT),
  '-c:v','libx264','-preset','medium','-crf','19','-profile:v','high','-movflags','+faststart','-c:a','aac','-b:a','192k',out],check=True)
