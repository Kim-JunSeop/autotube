"""doorglass2.py <clip>: per-pixel swaps between glass cyan and frame periwinkle from one frame to the next (counts pixels that flip)"""
import subprocess as sp,sys,numpy as np
from scipy import ndimage as nd
for c in sys.argv[1:]:
    p=sp.Popen(['ffmpeg','-v','error','-i',f'final/{c}.mp4','-f','rawvideo','-pix_fmt','rgb24','-vf','scale=540:960:flags=area','-'],stdout=sp.PIPE); last=None; i=0; ev=[]
    while True:
        q=p.stdout.read(540*960*3)
        if len(q)<540*960*3: break
        im=np.frombuffer(q,np.uint8).reshape(960,540,3).astype(np.int16); r,g,b=im[...,0],im[...,1],im[...,2]
        cy=(r>165)&(r<228)&(g>228)&(b>232)&(b-r>18); pw=(abs(r-118)<26)&(abs(g-128)<26)&(b>195); sm=im[::4,::4]
        if last is not None and np.abs(sm-last[2]).mean()<28:
            on=int(nd.binary_opening(cy&last[1],np.ones((3,3))).sum()); off=int(nd.binary_opening(pw&last[0],np.ones((3,3))).sum())
            if max(on,off)>60: ev.append((i,on,off))
        last=(cy,pw,sm); i+=1
    print(c,[f'{e[0]} ({e[0]/24:.2f}s) on{e[1]} off{e[2]}' for e in ev])
