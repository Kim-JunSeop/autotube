"""clipcheck.py <clip>: does a big creature's head pass through a visible person?"""
import sys,os,math
os.chdir('/home/claude/w2/eng'); sys.path[:0]=['bounce/tools','bounce/core']; import plan_story
d='bounce/clips/'+sys.argv[1]; fps,ss,fo,build=plan_story.load(d)
for bi in range(len(ss)):
    S=build(bi); B=S.bake(24); T=[p for p in B['props'] if p.get('kind')=='turkey']; hit={}
    if not T: continue
    for fr in B['frames']:
        t=fr['t']
        for tk in T:
            ks=tk['path']; j=max(0,min(len(ks)-2,int(t*12))); a,b=ks[j],ks[j+1]; u=(t-a[0])/max(1e-6,b[0]-a[0]); q=[a[i]+(b[i]-a[i])*u for i in range(len(a))]; vis=True
            for tv,v in tk['vis']:
                if t+1e-6>=tv: vis=v
            if not vis: continue
            x,y,yaw,z,pit=q[1],q[2],math.radians(q[3]),q[4],math.radians(q[5]); sc=q[6] if len(q)>6 else tk['scale']; dog=tk['style'].startswith('dog')
            box=((.62,1.0,2.62,1.6,2.9) if dog else (1.05,-1.3,3.0,1.0,6.4))
            for n,st in fr['actors'].items():
                if not st['vis'] or n.startswith('_'): continue
                ax,ay,az=st['loc']
                for hz in (4.6,3.0,1.2):
                    dx,dy,dz=ax-x,ay-y,az+hz-z; lx=dx*math.cos(yaw)+dy*math.sin(yaw); ly=-dx*math.sin(yaw)+dy*math.cos(yaw)
                    yy=ly*math.cos(pit)+dz*math.sin(pit); zz=-ly*math.sin(pit)+dz*math.cos(pit)
                    if abs(lx)<box[0]*sc+.55 and box[1]*sc-.4<yy<box[2]*sc+.45 and box[3]*sc-.5<zz<box[4]*sc+.5: hit.setdefault((tk['style'],tk['pos'][0],n),[]).append(round(t,2))
    if hit: print(sys.argv[1],'b%02d'%bi,{k:(v[0],v[-1],len(v)) for k,v in hit.items()})
print('checked',sys.argv[1])
