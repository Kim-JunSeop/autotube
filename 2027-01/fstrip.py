"""fstrip.py <clip> <first> <last> <out.jpg> [step] [cols] [crop w:h:x:y]: consecutive frames of a finished video"""
import subprocess as sp,sys,glob,os,shutil
from PIL import Image,ImageDraw
c,a,b,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; st=int(sys.argv[5]) if len(sys.argv)>5 else 1; n=int(sys.argv[6]) if len(sys.argv)>6 else 8; cr=sys.argv[7] if len(sys.argv)>7 else None
shutil.rmtree('/tmp/_fs',ignore_errors=True); os.makedirs('/tmp/_fs')
vf=f"select='between(n,{a},{b})*not(mod(n-{a},{st}))'"+(f',crop={cr}' if cr else '')+',scale=230:-2'
sp.run(['ffmpeg','-v','error','-i',f'final/{c}.mp4','-vf',vf,'-vsync','0','/tmp/_fs/%04d.png'],check=True)
F=sorted(glob.glob('/tmp/_fs/*.png')); W,H=Image.open(F[0]).size; w=Image.new('RGB',(n*W,((len(F)+n-1)//n)*H)); d=ImageDraw.Draw(w)
for i,f in enumerate(F):
    x,y=(i%n)*W,(i//n)*H; w.paste(Image.open(f).convert('RGB'),(x,y)); d.rectangle((x,y,x+26,y+11),fill='black'); d.text((x+2,y),str(a+i*st),fill='yellow')
w.save(o,quality=88); print(len(F),w.size)
