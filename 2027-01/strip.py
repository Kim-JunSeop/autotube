"""strip.py <clip> [beats e.g. 0,1,5-7] [step] : quick preview frames of whole beats with captions + opening text, one contact sheet per 3 beats."""
import json, os, shutil, subprocess, sys, glob
from concurrent.futures import ThreadPoolExecutor
E='/home/claude/w2/eng'; clip=sys.argv[1]; step=int(sys.argv[3]) if len(sys.argv)>3 else 7
RES=os.environ.get('RES','270x480'); TW,TH=[int(v) for v in RES.split('x')]
d=f'{E}/bounce/clips/{clip}'; os.makedirs(d,exist_ok=True); subprocess.run(f'cp -r /home/claude/w2/clips/{clip}/* {d}/',shell=True,check=True)
sys.path.insert(0,E+'/bounce/tools'); os.chdir(E)
import plan_story, post, grade as G
import numpy as np
from PIL import Image, ImageDraw
fps,ss,fo,b=plan_story.load(d); n=len(ss); sel=[]
for p in (sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2]!='all' else [f'0-{n-1}']):
    a,_,z=p.partition('-'); sel+=list(range(int(a),int(z or a)+1))
env0=dict(os.environ,LIBGL_ALWAYS_SOFTWARE='1',EGL_PLATFORM='surfaceless',PYTHONHASHSEED='0')
w0=f'/tmp/strip/{clip}'
def one(i):
    w=f'{w0}/{i}'; shutil.rmtree(w,ignore_errors=True); env=dict(env0,SEG=str(i))
    r=subprocess.run([sys.executable,'bounce/run.py',d+'/story.py','--fps','24','--curves','--out',w],env=env,capture_output=True,text=True)
    if r.returncode: return i,'BAKE '+r.stderr[-1500:]
    a=fo(ss[i][1],ss[i][2]); N=a[1]-a[0]
    r=subprocess.run(['/usr/local/bin/blender','-b','--python','bounce/render/blender_render.py','--',w+'/bake.json',w+'/frames','--res',RES,'--samples','3','--quality','preview','--blur','0','--dof','0','--frames',f'1-{N}','--step',str(step)],env=env,capture_output=True,text=True)
    return i,('ok' if 'RENDERED' in r.stdout else 'RENDER '+r.stdout[-1500:]+r.stderr[-1500:])
with ThreadPoolExecutor(2) as ex:
    for i,m in ex.map(one,sel):
        if m!='ok': print(i,m)
tm=json.load(open(d+'/timings.json')); pl=json.load(open(d+'/plan.json')); caps=[]; k=0
for bb in pl['beats']:
    for _ in bb['text'].split():
        t0=tm['times'][k][0]; t1=tm['times'][k+1][0] if k+1<len(tm['times']) else tm['duration']; t1=min(t1,max(tm['times'][k][1],t0+.12)+.4)
        caps.append([t0,t1,tm['words'][k].strip('".,!?;:').lower(),'word',bb.get('cap_y')]); k+=1
rows=[]
for i in sel:
    f0=fo(ss[i][1],ss[i][2])[0]; row=[]
    for f in sorted(glob.glob(f'{w0}/{i}/frames/*.png')):
        k=int(os.path.basename(f)[:-4]); t=(f0+k-1)/fps
        im=Image.open(f).convert('RGB'); a=G.grade(np.asarray(im,np.float32)/255,G.PRESETS['vivid']); im=Image.fromarray((a*255+.5).astype('uint8')).convert('RGBA')
        im=im.resize((540,960),Image.LANCZOS)
        live=[c for c in caps if c[0]<=t+1e-6<c[1]]
        if live: post._draw_caps(im,live,max(t,live[0][0]+.12),fps)
        if t<pl['hook']['until']: post.draw_hook(im,pl['hook']['lines'],t,pl['hook']['until'])
        im=im.convert('RGB').resize((TW,TH),Image.LANCZOS); dr=ImageDraw.Draw(im); dr.rectangle((0,0,78,13),fill='black'); dr.text((3,1),f'b{i} f{k} {(k-1)/fps:.2f}',fill='white'); row.append(im)
    rows.append(row)
os.makedirs('/tmp/sheets',exist_ok=True)
PER=int(os.environ.get('PER','3')); outs=[]
for q in range(0,len(rows),PER):
    ch=rows[q:q+PER]; W=max(len(r) for r in ch)*TW; im=Image.new('RGB',(W,TH*len(ch)),'#222')
    for y,r in enumerate(ch):
        for x,t in enumerate(r): im.paste(t,(x*TW,y*TH))
    p=f'/tmp/sheets/{clip}_{sel[q]:02d}.jpg'; im.save(p,quality=88); outs.append((p,im.size))
print(outs)
