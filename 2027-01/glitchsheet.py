"""glitchsheet.py <clip> <out.jpg>: for every one-frame pop, the frames before / at / after it around the block"""
import subprocess as sp,sys,numpy as np
from PIL import Image,ImageDraw
c,o=sys.argv[1:3]
raw=sp.run(['ffmpeg','-v','error','-i',f'final/{c}.mp4','-f','rawvideo','-pix_fmt','rgb24','-vf','scale=540:960:flags=area','-'],capture_output=True).stdout
X=np.frombuffer(raw,np.uint8).reshape(-1,960,540,3); x=X[:,::2,::2].astype(np.int16); B=30
g=lambda a: np.abs(a).mean(-1).reshape(480//B,B,270//B,B).mean((1,3)); H=[]
for i in range(1,len(x)-1):
    a,b,s=g(x[i]-x[i-1]),g(x[i+1]-x[i]),g(x[i+1]-x[i-1]); m=np.minimum(a,b); r=(m>14)&(m>3*s+3)
    if r.any():
        q=np.argwhere(r).mean(0); H.append((i,int(q[1]*B*2+30),int(q[0]*B*2+30)))
W=160; R=8; w=Image.new('RGB',(((len(H)+R-1)//R)*(3*W+14),R*(W+2)),'#111'); d=ImageDraw.Draw(w)
for k,(i,cx,cy) in enumerate(H):
    X0,Y0=(k//R)*(3*W+14),(k%R)*(W+2)
    for j in (-1,0,1):
        l=max(0,min(540-240,cx-120)); t=max(0,min(960-240,cy-120)); w.paste(Image.fromarray(X[i+j][t:t+240,l:l+240]).resize((W,W)),(X0+(j+1)*W,Y0))
    d.rectangle((X0,Y0,X0+62,Y0+12),fill='black'); d.text((X0+2,Y0),f'{i} {i/24:.2f}',fill='yellow')
w.save(o,quality=88); print(c,len(H),w.size)
