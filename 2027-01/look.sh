#!/bin/bash
# look.sh <clip> [fps]: contact sheets of the finished video, 8 x 5 frames each, with time stamps
c=$1; r=${2:-4}; rm -rf /tmp/look/$c; mkdir -p /tmp/look/$c
ffmpeg -v error -i final/$c.mp4 -vf "fps=$r,scale=234:416" /tmp/look/$c/f_%04d.png
python3 - $c $r <<'PY'
import sys,glob
from PIL import Image,ImageDraw
c,r=sys.argv[1],float(sys.argv[2]); F=sorted(glob.glob(f'/tmp/look/{c}/f_*.png')); P=40
for q in range(0,len(F),P):
    w=Image.new('RGB',(8*234,5*416),'#222'); d=ImageDraw.Draw(w)
    for i,f in enumerate(F[q:q+P]):
        x,y=(i%8)*234,(i//8)*416; w.paste(Image.open(f),(x,y)); d.rectangle((x,y,x+44,y+12),fill='black'); d.text((x+2,y),'%.2f'%((q+i)/r),fill='white')
    w.save(f'/tmp/look/{c}_{q//P+1}.jpg',quality=88)
print(len(F),'frames')
PY
