"""mixcheck.py: builds sfx.json from the bakes (no pictures) and the real mix, then compares effects with the voice word by word"""
import json,os,subprocess,sys
import numpy as np, soundfile as sf
E='/home/claude/w2/eng'; os.chdir(E); sys.path[:0]=[E+'/bounce/tools',E+'/bounce/core']
import plan_story, foley
for clip in sys.argv[1:] or ['promise','stuck','excuse']:
    d=f'{E}/bounce/clips/{clip}'; subprocess.run(f'cp -r /home/claude/w2/clips/{clip}/* {d}/',shell=True,check=True); fps,ss,fo,build=plan_story.load(d); sfx=[]; prev=None
    for i,(n,t0,t1,sn,_) in enumerate(ss):
        B=json.loads(json.dumps(build(i).bake(24))); base=fo(t0,t1)[0]/24; fx,bed=foley.segment(B,base,sn,prev); sfx+=fx; prev=sn
        sfx+=[[round(base+e['t'],3),e['name'],e.get('gain',1.0),e.get('dur')] for e in B['effects'] if e['kind']=='sfx']
    sfx.sort(key=lambda e:e[0]); json.dump(sfx,open(d+'/sfx.json','w')); json.dump([],open(d+'/amb.json','w'))
    tm=json.load(open(d+'/timings.json')); r=subprocess.run([sys.executable,E+'/audio_tools/mix.py','%.3f'%tm['duration']],cwd=d,env=dict(os.environ,MUSIC_DB='21'),capture_output=True,text=True); print(clip,r.stdout.strip()[-260:],r.stderr[-300:])
    # effects alone, same maths as the mix: mute the voice by comparing with a run that has no effects
    a,sr=sf.read(d+'/audio/mix.wav'); shutil_sfx=json.load(open(d+'/sfx.json')); json.dump([],open(d+'/sfx.json','w')); subprocess.run([sys.executable,E+'/audio_tools/mix.py','%.3f'%tm['duration']],cwd=d,env=dict(os.environ,MUSIC_DB='21'),capture_output=True); v,_=sf.read(d+'/audio/mix.wav'); json.dump(shutil_sfx,open(d+'/sfx.json','w'))
    subprocess.run([sys.executable,E+'/audio_tools/mix.py','%.3f'%tm['duration']],cwd=d,env=dict(os.environ,MUSIC_DB='21'),capture_output=True)
    fx=a-v; bad=[]
    for w,(s,e) in zip(tm['words'],tm['times']):
        i,j=int(s*sr),int(max(e,s+.08)*sr); R=lambda x:20*np.log10(np.sqrt(np.mean(x[i:j]**2))+1e-9); dd=R(v)-R(fx)
        if dd<2: bad.append((w,round(s,2),round(dd,1)))
    print('  words where effects are within 2 dB of the voice:',bad)
    from collections import Counter; print('  ',Counter(e[1] for e in sfx).most_common(24))
    l=subprocess.run(['ffmpeg','-hide_banner','-i',d+'/audio/final_audio.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; print('  ',[x.strip() for x in l.splitlines() if 'I:' in x or 'Peak:' in x][-2:])
