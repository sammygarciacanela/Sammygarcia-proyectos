import subprocess,sys,os
from PIL import Image,ImageFilter,ImageOps
S=sys.argv[1]; J=f'{S}/jpg'; R=f'{S}/raw'; O=f'{S}/seg'
GRADE="eq=contrast=1.06:brightness=-0.01:saturation=1.04:gamma=0.98,colorbalance=rs=-0.02:bs=0.03:rh=0.02,vignette=angle=PI/5,unsharp=5:5:0.3"
FPS=30; XF=0.45
# (kind, source, dur, zoom_from, zoom_to, [ss], focus_x, focus_y)
P=[('v','IMG_5540',4.3,1.00,1.06,0.0),
   ('v','IMG_5540',2.4,1.06,1.00,5.9),
   ('p','IMG_5542',3.3,1.00,1.08),
   ('p','IMG_5555',3.3,1.08,1.00),
   ('p','IMG_5556',2.9,1.00,1.08),
   ('p','IMG_5563',3.3,1.08,1.00),
   ('p','IMG_5564',3.3,1.00,1.08),
   ('h','IMG_5569',3.5,1.00,1.07),
   ('h','IMG_5573',3.5,1.07,1.00),
   ('p','IMG_5577',3.0,1.00,1.08),
   ('v','IMG_5582',3.0,1.00,1.06,1.5),
   ('p','IMG_5586',2.9,1.08,1.00),
   ('p','F28FA0D5',3.3,1.00,1.08),
   ('p','IMG_5594',2.9,1.08,1.00),
   ('p','IMG_5596',4.2,1.00,1.07)]
def zexpr(z0,z1,d):
    p=f"min(max(t/{d},0),1)"; s=f"({p}*{p}*(3-2*{p}))"
    return f"({z0}+({z1-z0})*{s})"
def cover(im,W,H):
    return ImageOps.fit(im,(W,H),Image.LANCZOS,centering=(0.5,0.45))
files=[]
for i,c in enumerate(P):
    k,n,d,z0,z1=c[:5]; out=f'{O}/{i:02d}.mp4'; files.append((out,d))
    Z=zexpr(z0,z1,d)
    zoom=f"scale=w='2*trunc(1080*{Z}/2)':h='2*trunc(1920*{Z}/2)':eval=frame:flags=bicubic,crop=1080:1920:x='(iw-1080)/2':y='(ih-1920)*0.45'"
    if k=='v':
        cmd=['ffmpeg','-v','error','-y','-ss',str(c[5]),'-t',str(d),'-i',f'{R}/{n}.MOV',
             '-vf',f"scale=1080:1920:flags=lanczos,fps={FPS},{zoom},{GRADE},format=yuv420p"]
    else:
        im=Image.open(f'{J}/{n}.jpg').convert('RGB')
        if k=='p': canvas=cover(im,2160,3840)
        else:
            bg=cover(im,540,960).filter(ImageFilter.GaussianBlur(28)); bg=bg.resize((2160,3840),Image.LANCZOS)
            from PIL import ImageEnhance; bg=ImageEnhance.Brightness(bg).enhance(0.55)
            fg=im.copy(); w=2160; h=round(im.height*w/im.width); fg=fg.resize((w,h),Image.LANCZOS)
            bg.paste(fg,(0,(3840-h)//2)); canvas=bg
        src=f'{O}/{i:02d}.png'; canvas.save(src)
        cmd=['ffmpeg','-v','error','-y','-loop','1','-framerate',str(FPS),'-t',str(d),'-i',src,
             '-vf',f"scale=1080:1920:flags=lanczos,{zoom},{GRADE},format=yuv420p"]
    cmd+=['-an','-r',str(FPS),'-c:v','libx264','-preset','medium','-crf','15',out]
    subprocess.run(cmd,check=True); print('ok',i,n,flush=True)
# xfade chain
inp=[];fc=[];prev='[0:v]';off=0
for i,(f,d) in enumerate(files): inp+=['-i',f]
off=files[0][1]
for i in range(1,len(files)):
    off-=XF; lab=f'[x{i}]'
    fc.append(f"{prev}[{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}{lab}"); prev=lab
    off+=files[i][1]
fade=f"{prev}fade=t=in:st=0:d=0.3,fade=t=out:st={off-0.6:.3f}:d=0.6[v]"
fc.append(fade)
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-f','lavfi','-t',f'{off:.3f}','-i','anullsrc=r=48000:cl=stereo',
  '-filter_complex',';'.join(fc),'-map','[v]','-map',f'{len(files)}:a','-c:v','libx264','-preset','slow','-crf','19',
  '-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-shortest',f'{S}/Viaje_Puerto_Rico.mp4'],check=True)
# timing guide
t=0
for i,(c,(f,d)) in enumerate(zip(P,files)):
    print(f"{t:5.1f}s  {c[1]}"); t+=d-XF
print('total',off)
