"""Coplanar faces of two materials flicker (z-fighting). Run from bounce/:  blender -b --python tools/zfight.py -- <set> [look json]"""
import sys,os,json,bpy,collections
sys.path[:0]=[os.path.join(os.getcwd(),'render'),os.getcwd()]
import sets as S
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; name=a[0]; look=json.loads(a[1]) if len(a)>1 else {}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S.build(name,bpy.context.scene,S.look_for(name,look) if look else S.look_for(name)); bpy.context.view_layer.update()
B=collections.defaultdict(list)
for o in bpy.context.scene.objects:
    if o.type!='MESH' or o.hide_render: continue
    M=o.matrix_world; R=M.to_3x3().inverted_safe().transposed(); me=o.data
    for p in me.polygons:
        n=(R@p.normal); 
        if n.length<1e-6: continue
        n.normalize(); vs=[M@me.vertices[i].co for i in p.vertices]; 
        if p.area*abs(M.to_3x3().determinant())**(2/3)<.12: continue
        d=n.dot(vs[0]); ax=Vector((0,0,1)) if abs(n.z)<.9 else Vector((0,1,0)); u=ax.cross(n).normalized(); w=n.cross(u)
        U=[v.dot(u) for v in vs]; W=[v.dot(w) for v in vs]; m=me.materials[p.material_index].name if me.materials else '-'
        B[tuple(round(c*50) for c in n)].append((d,min(U),max(U),min(W),max(W),m,o.name,sum(vs,Vector())/len(vs)))
seen=collections.defaultdict(lambda:[0,0,None])
for k,L in B.items():
    if k[2]<-40: continue
    L.sort(key=lambda t:t[0])
    for i,p in enumerate(L):
        for q in L[i+1:]:
            if q[0]-p[0]>.006: break
            if p[5]==q[5]: continue
            ov=max(0,min(p[2],q[2])-max(p[1],q[1]))*max(0,min(p[4],q[4])-max(p[3],q[3]))
            if ov>.12:
                s=seen[(tuple(c/50 for c in k),*sorted((p[5],q[5])))]; s[0]+=1; s[1]=max(s[1],ov); s[2]=s[2] or tuple(round(c,1) for c in (p[7] if ov>=.5*(p[2]-p[1])*(p[4]-p[3]) else q[7]))
print('ZF',name,look,len(seen),'pairs')
for k,v in sorted(seen.items(),key=lambda t:-t[1][1])[:25]: print('ZF   facing',k[0],k[1],'/',k[2],'x%d'%v[0],'overlap %.1f'%v[1],'at',v[2])
