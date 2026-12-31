import json
H='/home/claude/w2/hooks/'
def D(who,do,at=0,**k): return dict(who=who,do=do,at=at,**k)
def P(who,pose,face=None,at=0,**k): return D(who,'pose',at,pose=pose,keep=True,**({'face':face} if face else {}),**k)
def out(n,cast,beat): json.dump(dict(cast=cast,beats=[beat]),open(H+n+'.json','w'),indent=1)
PANIC={"arms.raise":[74,74],"arms.swing":[12,12]}
FLUNG={"arms.raise":[70,70],"arms.swing":[60,60],"legs.raise":[22,22],"torso.pitch":-22}
hero=lambda x,y,z,w,h,d=2.0: dict(name='hero',pos=[x,y,z],size=[w,d,h])
hold=lambda **k: dict(at=0,on='prop:hero',size=k.pop('size','medium'),height=k.pop('height','chest'),az=k.pop('az',0),move='hold',**k)
# A1 result first
out('a1',dict(dad='dad',mom='mom',leo='red'),dict(text="My dad is a donut.",set='kitchen',
 place=dict(dad=[0,1.6,0],mom=[-4.3,0.6,-20],leo=[4.3,0.6,20]),wear=dict(dad='donut'),life=[0,0],
 do=[P('dad',PANIC,'scream'),P('mom','hands_on_head','scream'),P('leo','hands_on_head','shock')],
 frames=[hero(0,1.2,-0.4,11.0,9.0)],shots=[hold()]))
# A2 problem first
out('a2',dict(dad='dad',mom='mom',leo='red',kai='kai',gran='grandma'),dict(text="Dad, don't eat that donut.",set='kitchen',
 place=dict(dad=[-0.5,2.2,4],leo=[2.4,1.0,46],kai=[5.3,-1.0,18],gran=[-4.2,-0.9,-14]),wear=dict(kai='gamepad',gran='mug'),life=[0,0],
 props=[dict(prop='donut_box',name='box',on='kitchen_table',x=0,y=-4.6)],
 do=[D('dad','hold',0,item='donut',arm='down'),P('dad',{"rarm.swing":80,"rarm.twist":10,"rarm.raise":2,"head.nod":10,"larm.swing":30,"larm.raise":24},'love',0),
     P('leo',{"arms.swing":[96,96],"arms.twist":[-6,10],"torso.pitch":-6},'scream'),P('kai',PANIC,'scream'),P('gran','both_arms_up','scream')],
 frames=[hero(0.5,1.0,-0.6,11.2,10.0)],shots=[hold()]))
# A3 moment first
out('a3',dict(dad='dad',mom='mom',leo='red'),dict(text="One bite, and Dad was a donut.",set='kitchen',
 place=dict(dad=[0,1.6,0],mom=[-4.3,0.6,-20],leo=[4.3,0.6,20]),life=[0,0],
 do=[P('dad',PANIC,'shock'),D('dad','become',0.3,item='donut'),P('mom',FLUNG,'scream',0.2),P('leo',FLUNG,'scream',0.2),D('mom','tilt',0.0,pitch=-16,z=0.9),D('leo','tilt',0.0,pitch=-16,z=0.9)],
 frames=[hero(0,1.2,-0.4,11.4,9.4)],fireworks=[dict(at=0.3,pos=[0,0.9,4.7],color="#ff7ab8",radius=5.2,n=30,size=0.75),dict(at=0.3,pos=[0,0.9,4.7],color="#ffd23f",radius=4.0,n=16,size=0.5)],shots=[hold()]))
# C1 result first
out('c1',dict(kai='kai',teach='teacher',leo='red'),dict(text="Kai doesn't have a dog. He does now.",set='classroom',look=dict(desk_x=[-14.0,-8.0,8.0,14.0]),
 place=dict(kai=[3.0,3.0,10],teach=[-3.6,2.8,-20]),life=[0,0],
 turkeys=[dict(id='dog',style='dog:paper',scale=3.9,at=[-0.2,-7.2,0])],
 do=[P('kai','hands_on_head','scream'),P('teach',{"rarm.swing":130,"rarm.raise":20,"larm.raise":30},'shock')],
 frames=[hero(-0.2,0.0,-0.2,11.6,12.6)],shots=[hold()]))
# C2 problem first
out('c2',dict(teach='teacher',leo='red',zoe='zoe'),dict(text="Where's your homework? Be careful what you say.",set='classroom',look=dict(desk_x=[-14.0,-8.6,8.6,14.0]),
 place=dict(leo=[1.4,2.6,8],teach=[-3.5,3.0,-52],zoe=[5.0,-0.6,16]),life=[0,0],bugs=dict(zoe=1),
 turkeys=[dict(id='dog',style='dog:paper',scale=3.1,at=[-0.9,-7.4,0])],
 do=[P('leo','shrug','worried'),P('teach',{"rarm.swing":92,"rarm.raise":0,"larm.raise":26,"larm.twist":22},'angry'),P('zoe','hips','dizzy')],
 frames=[hero(0.2,1.0,-0.3,11.4,10.8)],shots=[hold()]))
# C3 moment first
out('c3',dict(ben='ben',leo='red',teach='teacher'),dict(text="Ben said aliens took his homework. Then they took Ben.",set='school_front',
 place=dict(ben=[0,0.4,0],leo=[4.0,2.2,24],teach=[-4.1,2.2,-24]),life=[0,0],flying=dict(ben=3.4),
 props=[dict(prop='ufo',name='ufo',pos=[0,0.2,11.4]),dict(prop='beam',name='beam',pos=[0,0.2,0],scale=0.9),
        dict(prop='homework',name='paper1',pos=[2.3,2.0,7.4],path=[[0,2.3,2.0,20,7.4,-72],[3,2.3,2.0,20,7.4,-72]]),dict(prop='homework',name='paper2',pos=[-2.5,1.6,5.0],path=[[0,-2.5,1.6,-25,5.0,-80],[3,-2.5,1.6,-25,5.0,-80]]),dict(prop='homework',name='paper3',pos=[-1.6,2.2,9.2],path=[[0,-1.6,2.2,-10,9.2,-60],[3,-1.6,2.2,-10,9.2,-60]])],
 do=[P('ben',{"arms.raise":[96,96],"legs.raise":[24,24],"head.nod":-8},'scream'),P('leo','hands_on_head','shock'),P('teach','point','shock')],
 frames=[hero(0,1.0,0.2,10.6,14.8)],shots=[hold(height='chest')]))

# ---------------------------------------------------------------- B: say the same word together and you stick
C9=dict(jax='jax',nora='nora',zoe='zoe',theo='theo',kai='kai',lily='lily',tess='tess',milo='milo',ivy='dex',leo='red',mia='mia',teach='teacher')
def blob(y=0.0,s=1.0):
    """nine kids in one big ball: (who, x, y, z, pitch, roll, yaw)"""
    return [('jax',-3.3,y+0.6,0.0,0,-9,-14),('zoe',-1.1,y+1.2,0.0,0,-3,-4),('theo',1.1,y+1.2,0.0,0,4,4),('kai',3.3,y+0.6,0.0,0,10,14),
            ('lily',-2.9,y+0.2,3.7,0,-70,-6),('tess',0.0,y+0.7,3.75,0,5,0),('milo',2.9,y+0.2,3.6,0,74,6),
            ('nora',-1.9,y-0.4,6.05,0,82,4),('ivy',2.1,y-0.6,5.9,0,-84,-4)]
B9=blob(0.0)
faces=['scream','worried','dizzy','shock','cry','angry','scream','dizzy','pain']
arms=[{"arms.raise":[60,20]},{"arms.raise":[18,30],"arms.swing":[30,60]},{"arms.swing":[70,20],"arms.raise":[10,30]},{"arms.raise":[20,62]},
      {"arms.raise":[80,40]},{"arms.raise":[96,96]},{"arms.raise":[40,84]},{"arms.raise":[70,70]},{"arms.raise":[88,60],"arms.swing":[20,40]}]
def stuck(y=0.0,only=None):
    pl,do={},[]
    for (w,x,yy,z,pi,ro,ya),f,a in zip(blob(y),faces,arms):
        if only and w not in only: continue
        pl[w]=[x,yy,ya]; do+=[P(w,a,f),D(w,'tilt',0,pitch=pi,roll=ro,z=z,wob=4)]
    return pl,do
allc=lambda pl: [[a,b,0,'end'] for i,a in enumerate(pl) for b in list(pl)[i+1:]]
pl,do=stuck(0.0)
out('b1',C9,dict(text="Nine kids said one word. Now they're one blob.",set='school_hall',place={**pl,'teach':[-6.0,3.4,-34],'leo':[6.0,3.4,34]},life=[0,0],do=do+[P('teach','hands_on_head','shock'),P('leo','hands_on_head','scream')],contacts=allc(pl),
 frames=[hero(0,0.6,-0.4,11.6,13.4)],shots=[hold()]))
pl,do=stuck(-4.6)
MOUTH={"arms.swing":[101,95],"arms.twist":[62,60],"head.nod":-3}
out('b2',C9,dict(text="Don't say it together.",set='school_hall',place={**pl,'leo':[2.0,3.8,-12],'mia':[-2.0,3.8,12]},life=[0,0],do=do+[P('leo',MOUTH,'shock'),P('mia',MOUTH,'worried')],contacts=allc(pl),
 frames=[hero(0,3.0,-0.3,8.4,10.0)],shots=[hold()]))
out('b3',C9,dict(text="They both said hi. Now they're stuck.",set='school_hall',place=dict(jax=[1.02,2.6,-16],nora=[-1.02,2.6,16],leo=[4.4,-0.6,22],mia=[-4.4,-0.6,-22],teach=[0.0,-4.2,0]),life=[2,1],
 do=[P('jax',{"rarm.raise":78,"rarm.swing":60,"larm.raise":10,"head.tilt":-12},'pain'),P('nora',{"larm.raise":78,"larm.swing":60,"rarm.raise":10,"head.tilt":12},'pain'),
     D('jax','tilt',0,roll=9),D('nora','tilt',0,roll=-9),P('leo','hands_on_head','shock'),P('mia','hands_on_head','shock'),P('teach','both_arms_up','shock')],
 contacts=[['jax','nora',0,'end']],bursts=[dict(at=0.86,pos=[0,3.6,5.0],radius=2.6,n=13,frames=5)],frames=[hero(0,2.0,-0.4,9.6,9.0)],shots=[hold()]))
