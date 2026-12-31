"""stillc.py <clip> <beat> <sec> <out> [res] [samples] [quality]: one frame of a finished clip plan, with grade, caption and opening text"""
import json,os,subprocess,sys,shutil
E='/home/claude/w2/eng'; clip,beat,sec,out=sys.argv[1:5]; res=sys.argv[5] if len(sys.argv)>5 else '540x960'; smp=sys.argv[6] if len(sys.argv)>6 else '16'; q=sys.argv[7] if len(sys.argv)>7 else 'final'
d=f'{E}/bounce/clips/{clip}'; w=f'/tmp/stc/{clip}_{beat}'; shutil.rmtree(w,ignore_errors=True); sys.path.insert(0,E+'/bounce/tools'); os.chdir(E)
import plan_story,post,grade as G,numpy as np
from PIL import Image
fps,ss,fo,b=plan_story.load(d); a=fo(ss[int(beat)][1],ss[int(beat)][2]); n=a[1]-a[0]; f=max(1,min(n,int(float(sec)*fps)+1))
env=dict(os.environ,SEG=beat,LIBGL_ALWAYS_SOFTWARE='1',EGL_PLATFORM='surfaceless',PYTHONHASHSEED='0')
r=subprocess.run([sys.executable,'bounce/run.py',d+'/story.py','--fps','24','--curves','--out',w],env=env,capture_output=True,text=True)
if r.returncode: print(r.stderr[-2000:]); sys.exit(1)
r=subprocess.run(['/usr/local/bin/blender','-b','--python','bounce/render/blender_render.py','--',w+'/bake.json',w+'/frames','--res',res,'--samples',smp,'--quality',q,'--blur','0','--dof','0','--frames',f'{f}-{f}'],env=env,capture_output=True,text=True)
if 'RENDERED' not in r.stdout: print(r.stdout[-2000:],r.stderr[-2000:]); sys.exit(1)
im=np.asarray(Image.open(f'{w}/frames/{f:04d}.png').convert('RGB'),np.float32)/255; im=Image.fromarray((G.grade(im,G.PRESETS['vivid'])*255+.5).astype('uint8')).convert('RGBA')
tm=json.load(open(d+'/timings.json')); pl=json.load(open(d+'/plan.json')); t=(a[0]+f-1)/fps; k=0
for bb in pl['beats']:
    for _ in bb['text'].split():
        t0=tm['times'][k][0]; t1=tm['times'][k+1][0] if k+1<len(tm['times']) else tm['duration']; t1=min(t1,max(tm['times'][k][1],t0+.12)+.4)
        if t0<=t+1e-6<t1: post._draw_caps(im,[[t0,t1,tm['words'][k].strip('".,!?;:').lower(),'word',bb.get('cap_y')]],max(t,t0+.12),fps)
        k+=1
if t<pl['hook']['until']: post.draw_hook(im,pl['hook']['lines'],t,pl['hook']['until'])
im.convert('RGB').save(out,quality=93); print(out,'t=%.2f'%t)
