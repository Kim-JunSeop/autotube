"""glitch.py <clip>: single-frame pops - a block that jumps for one frame and comes back (missing object, black tile, wrong render)"""
import subprocess as sp,sys,numpy as np
for c in sys.argv[1:]:
    raw=sp.run(['ffmpeg','-v','error','-i',f'final/{c}.mp4','-f','rawvideo','-pix_fmt','rgb24','-vf','scale=270:480:flags=area','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.uint8).reshape(-1,480,270,3).astype(np.int16)
    B=30; g=lambda a: np.abs(a).mean(-1).reshape(480//B,B,270//B,B).mean((1,3))
    hits=[]
    for i in range(1,len(x)-1):
        a,b,s=g(x[i]-x[i-1]),g(x[i+1]-x[i]),g(x[i+1]-x[i-1]); m=np.minimum(a,b); r=(m>14)&(m>3*s+3)
        if r.any(): hits.append((i,round(i/24,2),int(r.sum()),float(m[r].max().round(1)),[(int(q[1])*B*4+60,int(q[0])*B*4+60) for q in np.argwhere(r)[:3]]))
    print(c,len(x),'frames; one-frame pops:',len(hits)); [print('   ',h) for h in hits[:40]]
