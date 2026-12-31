"""pace.py <clip>: puts short silences after chosen lines (visual gags need air) and a tail at the end. Always starts from
the untouched voice (audio/vo0.wav, timings0.json), so it can be run again."""
import json, os, shutil, sys
import numpy as np, soundfile as sf
P={'promise':({0:.20,3:.10,4:.30,5:.25,8:.80,9:.10,10:.50,11:.75,12:.20},1.15),
   'stuck':({2:.42,3:.28,4:.20,6:.60,7:.60,8:.30,9:.50,10:.45},1.15),
   'excuse':({0:.10,3:.15,4:.28,5:.15,6:.35,8:.48,9:.10,10:.20,11:.45},1.35)}
for n in sys.argv[1:] or P:
    d=f'/home/claude/w2/clips/{n}/'; gaps,tail=P[n]
    if not os.path.exists(d+'timings0.json'): shutil.copy(d+'timings.json',d+'timings0.json'); shutil.move(d+'audio/vo.wav',d+'audio/vo0.wav')
    t=json.load(open(d+'timings0.json')); b=json.load(open(d+'beats.json')); x,sr=sf.read(d+'audio/vo0.wav',dtype='float32')
    ends=[]; k=0
    for s in b: k+=len(s.split()); ends.append(k-1)
    T=[list(v) for v in t['times']]; out=[]; last=0; shift=0.0; new=[]
    cuts={}
    for i,g in gaps.items():
        w=ends[i]; e,s=t['times'][w][1],t['times'][w+1][0]; cuts[w]=(max(0.0,min(s-0.012,(e+s)/2 if s-e>0.03 else s-0.012)),g)
    for w,(st,en) in enumerate(t['times']):
        new.append([round(st+shift,3),round(en+shift,3)])
        if w in cuts:
            c,g=cuts[w]; j=int(c*sr); seg=x[last:j].copy(); f=min(len(seg),int(.006*sr)); seg[-f:]*=np.linspace(1,0,f); out+=[seg,np.zeros(int(g*sr),'float32')]
            nx=x[j:j+f]; x[j:j+f]=nx*np.linspace(0,1,len(nx)); last=j; shift+=int(g*sr)/sr
            new[-1][1]=round(min(new[-1][1],c+shift-g),3)
    out.append(x[last:]); y=np.concatenate(out+[np.zeros(int(tail*sr),'float32')]); sf.write(d+'audio/vo.wav',y,sr,subtype='PCM_16')
    json.dump(dict(words=t['words'],times=new,duration=round(len(y)/sr,3)),open(d+'timings.json','w'))
    k=0; tt=[]
    for s in b: tt.append(new[k][0]); k+=len(s.split())
    tt[0]=0; tt.append(len(y)/sr); print(n,'%.2fs'%(len(y)/sr),' '.join('b%02d:%.2f'%(i,tt[i+1]-tt[i]) for i in range(len(b))),'max gap level at cuts ok')
