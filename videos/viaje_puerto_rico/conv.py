import sys,os,glob
from PIL import Image, ImageOps
import pillow_heif; pillow_heif.register_heif_opener()
src,dst=sys.argv[1],sys.argv[2]
for f in sorted(glob.glob(src+'/*')):
    if f.upper().endswith(('.HEIC','.JPG')):
        im=ImageOps.exif_transpose(Image.open(f)).convert('RGB')
        n=os.path.splitext(os.path.basename(f))[0]
        im.save(f'{dst}/{n}.jpg',quality=95)
        try:
            dt=Image.open(f).getexif().get(306)
        except Exception: dt=None
        print(n,im.size,dt)
