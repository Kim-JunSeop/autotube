"""full.py <clip> <out.jpg> <t> [<t> ...]: full-size frames of a finished video side by side"""
import subprocess as sp,sys
from PIL import Image
c,o,T=sys.argv[1],sys.argv[2],sys.argv[3:]; w=Image.new('RGB',(len(T)*640,1138))
for i,t in enumerate(T):
    sp.run(['ffmpeg','-v','error','-y','-ss',t,'-i',f'final/{c}.mp4','-frames:v','1','/tmp/_f.png'],check=True); w.paste(Image.open('/tmp/_f.png').convert('RGB').resize((640,1138),Image.LANCZOS),(i*640,0))
w.save(o,quality=90)
