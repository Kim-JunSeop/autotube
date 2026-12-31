"""cmpold.py <clip>: which frames differ between the first finished file and the corrected one, and by how much"""
import subprocess as sp,sys,numpy as np
c=sys.argv[1]; P=[sp.Popen(['ffmpeg','-v','error','-i',f,'-f','rawvideo','-pix_fmt','rgb24','-vf','scale=270:480:flags=area','-'],stdout=sp.PIPE) for f in (f'final/first/{c}.mp4',f'final/{c}.mp4')]; i=0; ch=[]; N=270*480*3
while True:
    a,b=[p.stdout.read(N) for p in P]
    if len(a)<N or len(b)<N: print('ends',len(a),len(b),'frames',i); break
    d=np.abs(np.frombuffer(a,np.uint8).astype(np.int16)-np.frombuffer(b,np.uint8)).reshape(480,270,3).max(-1); n=int((d>24).sum())
    if n>25: ch.append((i,n))
    i+=1
r=[]; 
for f,n in ch:
    if r and f==r[-1][1]+1: r[-1][1]=f; r[-1][2]=max(r[-1][2],n)
    else: r.append([f,f,n])
print(c,'changed frames:',[f'{a}-{b} (max {n}px)' for a,b,n in r])
