"""Small helpers for writing plan.json files (Weird Rule Town, 2027-01)."""
import json
W='/home/claude/w2/clips/'
def D(who,do,at=0,**k): return dict(who=who,do=do,at=at,**k)
def F(who,face,at='pre'): return D(who,'face',at,face=face)
def P(who,pose,face=None,at='pre',**k): return D(who,'pose',at,pose=pose,keep=True,**({'face':face} if face else {}),**k)
def Fs(face,at,*who): return [F(w,face,at) for w in who]
def Ps(pose,face,at,*who): return [P(w,pose,face,at) for w in who]
def J(who,at,peak=1.0,dur=.36,pose=None,face=None,by=(0,0,0),start=None,**k):
    """small quiet jump / hop to a side, keeps its own pose"""
    return D(who,'launch',at,by=list(by),peak=peak,dur=dur,pose=pose or {},quiet=True,**({'face':face} if face else {}),**({'start':list(start)} if start else {}),**k)
def fr(name,x,y,width,top=5.7,at=.36,ground=None):
    """framing box: shows `width` studs across; the point `top` studs high sits `at` (0..1) from the top of the picture, or the
    floor sits at `ground`"""
    FH=width/0.5625; h=0.52*FH
    if ground: at=ground-top/FH
    z0=top-(0.86-at)*FH
    return dict(name=name,pos=[x,y,round(z0,2)],size=[round(width*.8,2),2,round(h,2)])
def sh(on,at=0,az=0,**k): return dict(at=at,on='prop:'+on,size=k.pop('size','medium'),height=k.pop('height','chest'),az=az,move=k.pop('move','hold'),**k)
def shot(on,size='medium',height='chest',az=0,at=0,**k): return dict(on=on,size=size,height=height,az=az,at=at,**k)
PANIC={"arms.raise":[74,74],"arms.swing":[12,12]}
FLUNG={"arms.raise":[70,70],"arms.swing":[60,60],"legs.raise":[22,22],"torso.pitch":-22}
OATH={"rarm.swing":178,"rarm.raise":-4,"larm.swing":78,"larm.twist":58,"head.nod":-4}       # right hand up, left on the heart
CLAWS={"arms.swing":[92,92],"arms.twist":[20,20],"arms.raise":[8,8],"head.nod":-8,"torso.pitch":8}
YELL={"arms.swing":[46,46],"arms.raise":[34,34],"torso.pitch":16,"head.nod":-14}
WAVE_R={"rarm.raise":-25,"rarm.swing":162,"head.tilt":8}; WAVE_L={"larm.raise":-25,"larm.swing":162,"head.tilt":-8}
SQ_L={"rarm.raise":78,"rarm.swing":60,"larm.raise":10,"head.tilt":-10}; SQ_R={"larm.raise":78,"larm.swing":60,"rarm.raise":10,"head.tilt":10}
TUG_L={"rarm.raise":104,"rarm.swing":30,"larm.raise":26,"larm.swing":30,"head.tilt":16,"torso.roll":10}; TUG_R={"larm.raise":104,"larm.swing":30,"rarm.raise":26,"rarm.swing":30,"head.tilt":-16,"torso.roll":-10}
ZERO={"arms.swing":[0,0],"arms.raise":[0,0],"arms.twist":[0,0],"torso.roll":0,"head.nod":0,"head.tilt":0}
def full(p):
    """dict pose -> every upper-body channel named, so nothing is left over from the pose before"""
    if not isinstance(p,dict): return p
    q={}
    for side,i in (('l',0),('r',1)):
        for c in ('swing','raise','twist'):
            v=p.get('arms.'+c); q[f'{side}arm.{c}']=p.get(f'{side}arm.{c}',v[i] if isinstance(v,(list,tuple)) else (v or 0))
    for c in ('torso.roll','head.nod','head.tilt'): q[c]=p.get(c,0)
    q['torso.pitch']=p.get('torso.pitch',0)
    if 'legs.raise' in p or 'legs.swing' in p or not p.get('torso.pitch'): q['legs.raise']=p.get('legs.raise',[0,0]); q['legs.swing']=p.get('legs.swing',[0,0])
    for c,v in p.items():
        if c not in q and not c.startswith('arms.'): q[c]=v
    return q
def plus(at,dt):
    """'w6+0.08' + 0.02 -> 'w6+0.1' (the plan language takes one offset only)"""
    import re
    if isinstance(at,(int,float)): return round(at+dt,3)
    m=re.match(r"(w\d+)([+-][\d.]+)?$",at); return '%s%+.3f'%(m.group(1),float(m.group(2) or 0)+dt)
def tug(l,r,t0,t1,x=0.0,y=0.0,d=.6,fl='worried',fr_='worried',goo=True):
    """l (at +x) and r (at -x) pull away from each other at t0 (gum strings) and snap back together at t1 -> (do, props)"""
    do=[J(l,t0,.15,.14,TUG_L,fl,by=(d,0,0)),J(r,t0,.15,.14,TUG_R,fr_,by=(-d,0,0)),J(l,t1,.1,.09,SQ_L,'pain',by=(0,0,0),start=(d,0,0)),J(r,t1,.1,.09,SQ_R,'pain',by=(0,0,0),start=(-d,0,0))]
    return do,[dict(prop='goo',name='goo',pos=[x,y,0.1],show=plus(t0,.05),hide=t1)]
def contacts(*who): return [[a,b,0,'end'] for i,a in enumerate(who) for b in who[i+1:]]
def check_times(o,path=''):
    import re
    if isinstance(o,dict):
        for k,v in o.items(): check_times(v,path+'.'+str(k))
    elif isinstance(o,(list,tuple)):
        for i,v in enumerate(o): check_times(v,path+'[%d]'%i)
    elif isinstance(o,str) and re.match(r"w\d",o): assert re.match(r"w\d+([+-][\d.]+)?$",o),('bad time',o,path)
def out(n,cast,bs,hook,**top):
    check_times(bs)
    T=json.load(open(W+n+'/beats.json')); assert len(T)==len(bs),(n,len(T),len(bs))
    for t,b in zip(T,bs):
        b['text']=t; b.setdefault('life',[0,0])
        for d in b.get('do',[]):
            if isinstance(d.get('pose'),dict): d['pose']=full(d['pose'])
        B=b.get('ball') or {}
        if isinstance(B.get('crowd_pose'),dict): B['crowd_pose']=full(B['crowd_pose'])
    used={w for b in bs for w in b['place']}
    json.dump(dict(cast={k:v for k,v in cast.items() if k in used},hook=hook,beats=bs,**top),open(W+n+'/plan.json','w'),indent=1)
