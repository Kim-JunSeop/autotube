set -e
O=$1; M=$(python -c "import json;print(json.load(open('../job/job.json'))['mode'])")
for c in $(python -c "import json;print(*json.load(open('../job/job.json'))['clips'])"); do
  if [ $M = stills ]; then
    python - $c $O <<'P'
import sys,glob,re,os
from PIL import Image,ImageDraw
c,o=sys.argv[1:]; fs=sorted(glob.glob(f'bounce/clips/{c}/segs/*/frames/*.png'),key=lambda p:[int(x) for x in re.findall(r'/(\d+)',p)])
W,H=234,416; n=8
for k in range(0,len(fs),24):
    im=Image.new('RGB',(W*n,H*3)); d=ImageDraw.Draw(im)
    for j,f in enumerate(fs[k:k+24]):
        x,y=j%n*W,j//n*H; im.paste(Image.open(f).convert('RGB').resize((W,H)),(x,y)); a=re.findall(r'/(\d+)',f); d.rectangle((x,y,x+62,y+14),fill='black'); d.text((x+3,y+1),f'b{a[0]} f{a[1]}',fill='white')
    im.save(f'{o}/{c}_{k//24+1:02d}.jpg',quality=86)
P
  else
    python make_video.py post $c && mkdir -p $O/$c && cp bounce/clips/$c/out.mp4 bounce/clips/$c/sheet_*.jpg $O/$c/
  fi
done
