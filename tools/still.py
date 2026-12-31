"""still.py <plan.json> <beat> <seconds> <out.png> [res] [samples] [quality]: one frame of one beat with the real engine."""
import json, os, shutil, subprocess, sys
E='/home/claude/w2/eng'; pj,beat,sec,out=sys.argv[1:5]; res=sys.argv[5] if len(sys.argv)>5 else '360x640'; smp=sys.argv[6] if len(sys.argv)>6 else '6'; q=sys.argv[7] if len(sys.argv)>7 else 'preview'
name='h_'+os.path.basename(pj)[:-5]; d=f'{E}/bounce/clips/{name}'; os.makedirs(d,exist_ok=True); shutil.copy(pj,d+'/plan.json')
open(d+'/story.py','w').write('import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))\nimport plan_story\nFPS, SEGMENTS, frames_of, build_i = plan_story.load(os.path.dirname(os.path.abspath(__file__)))\ndef build():\n    return build_i(int(os.environ.get("SEG", "0")))\n')
w=f'/tmp/hk/{name}_{beat}'; shutil.rmtree(w,ignore_errors=True)
sys.path.insert(0,E+'/bounce/tools'); os.chdir(E)
import plan_story
fps,ss,fo,b=plan_story.load(d); a=fo(ss[int(beat)][1],ss[int(beat)][2]); n=a[1]-a[0]; f=max(1,min(n,int(float(sec)*fps)+1))
env=dict(os.environ,SEG=beat,LIBGL_ALWAYS_SOFTWARE='1',EGL_PLATFORM='surfaceless',PYTHONHASHSEED='0')
r=subprocess.run([sys.executable,'bounce/run.py',d+'/story.py','--fps','24','--curves','--out',w],env=env,capture_output=True,text=True)
if r.returncode: print(r.stdout[-1500:],r.stderr[-3000:]); sys.exit(1)
r=subprocess.run(['/usr/local/bin/blender','-b','--python','bounce/render/blender_render.py','--',w+'/bake.json',w+'/frames','--res',res,'--samples',smp,'--quality',q,'--blur','0','--dof','0','--frames',f'{f}-{f}'],env=env,capture_output=True,text=True)
if 'RENDERED' not in r.stdout: print(r.stdout[-2500:],r.stderr[-3000:]); sys.exit(1)
shutil.copy(f'{w}/frames/{f:04d}.png',out); print(out,'frame',f,'of',n)
