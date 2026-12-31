"""preview.py <clip>: every frame at 270x480 (quick quality) + the real sound mix -> /tmp/prev/<clip>.mp4"""
import json,os,shutil,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
E='/home/claude/w2/eng'; clip=sys.argv[1]; d=f'{E}/bounce/clips/{clip}'; subprocess.run(f'cp -r /home/claude/w2/clips/{clip}/* {d}/',shell=True,check=True)
sys.path.insert(0,E+'/bounce/tools'); os.chdir(E); import plan_story
fps,ss,fo,b=plan_story.load(d); env0=dict(os.environ,LIBGL_ALWAYS_SOFTWARE='1',EGL_PLATFORM='surfaceless',PYTHONHASHSEED='0'); t0=time.time()
def one(i):
    w=f'{d}/segs/{i}'; shutil.rmtree(w,ignore_errors=True); env=dict(env0,SEG=str(i))
    r=subprocess.run([sys.executable,'bounce/run.py',d+'/story.py','--fps','24','--curves','--out',w],env=env,capture_output=True,text=True)
    if r.returncode: return i,'BAKE '+r.stderr[-800:]
    a=fo(ss[i][1],ss[i][2]); N=a[1]-a[0]
    r=subprocess.run(['/usr/local/bin/blender','-b','--python','bounce/render/blender_render.py','--',w+'/bake.json',w+'/frames','--res','270x480','--samples','2','--quality','preview','--blur','0','--dof','0','--frames',f'1-{N}'],env=env,capture_output=True,text=True)
    return i,('ok' if 'RENDERED' in r.stdout else 'RENDER '+r.stdout[-800:]+r.stderr[-800:])
with ThreadPoolExecutor(2) as ex:
    for i,m in ex.map(one,range(len(ss))): print(clip,i,m,'%.0fs'%(time.time()-t0),flush=True)
r=subprocess.run([sys.executable,'make_video.py','post',clip],capture_output=True,text=True); print(r.stdout[-700:],r.stderr[-700:])
os.makedirs('/tmp/prev',exist_ok=True); shutil.copy(d+'/out.mp4',f'/tmp/prev/{clip}.mp4'); print('DONE',clip,'%.0fs'%(time.time()-t0),flush=True)
