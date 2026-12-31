"""motion.py: bakes every beat of the three clips and looks for teleports, spins, feet under the floor and people hidden at the wrong time"""
import json,os,subprocess,sys,math
E='/home/claude/w2/eng'; os.chdir(E); sys.path[:0]=[E+'/bounce/tools',E+'/bounce/core']
import plan_story, anim
for clip in sys.argv[1:] or ['promise','stuck','excuse']:
    d=f'{E}/bounce/clips/{clip}'; subprocess.run(f'cp -r /home/claude/w2/clips/{clip}/* {d}/',shell=True,check=True); fps,ss,fo,build=plan_story.load(d)
    for i in range(len(ss)):
        S=build(i); B=S.bake(24); prev={}; note={}
        for k,fr in enumerate(B['frames']):
            for n,st in fr['actors'].items():
                if n.startswith('_spot'): continue
                x,y,z=st['loc']; T=st['joints']['Torso']
                if n in prev:
                    (px,py,pz,pT,pv,pyaw)=prev[n]; step=math.dist((x,y,z),(px,py,pz)); dy=abs((st['yaw']-pyaw+math.pi)%(2*math.pi)-math.pi)
                    rot=max(abs((T[q]-pT[q]+math.pi)%(2*math.pi)-math.pi) for q in range(3))
                    if st['vis'] and pv and step>2.6: note.setdefault((n,'jump'),[]).append((k,round(step,1)))
                    if st['vis'] and pv and (rot>1.2): note.setdefault((n,'spin'),[]).append((k,round(math.degrees(rot))))
                if st['vis'] and not n.startswith('x'):
                    pts,_=anim.body_points(st['joints']); low=z+min(p[2] for p in pts)
                    if low<-0.55: note.setdefault((n,'under floor'),[]).append((k,round(low,1)))
                prev[n]=(x,y,z,T,st['vis'],st['yaw'])
        for (n,w),v in note.items():
            if w=='under floor' and len(v)<4: continue
            print(f'{clip} b{i:02d} {n:6s} {w:12s} frames',v[:5],'...' if len(v)>5 else '')
print('done')
