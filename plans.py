import json
W='/home/claude/wrt/clips/'
def beats(n): return json.load(open(W+n+'/beats.json'))
def D(who,do,at=0,**k): return dict(who=who,do=do,at=at,**k)
def F(who,face,at=0): return D(who,'face',at,face=face)
def shot(on,size='medium',height='chest',az=0,at=0,**k): return dict(on=on,size=size,height=height,az=az,at=at,**k)
BELLY={"arms.swing":[42,42],"arms.twist":[55,55],"torso.pitch":10,"head.nod":12}
def out(n,cast,bs,**top):
    T=beats(n); assert len(T)==len(bs),(n,len(T),len(bs))
    for t,b in zip(T,bs):
        b['text']=t; b.setdefault('life',[0,0])
        for v in b['place'].values():                      # everyone turned a little toward the middle
            if abs(v[2])<90 and v[0]*v[2]<0: v[2]=-v[2]
    json.dump(dict(cast=cast,beats=bs,**top),open(W+n+'/plan.json','w'),indent=1)

# ------------------------------------------------------------ 1. growl
C=dict(leo='red',mia='mia',mom='mom',teach='teacher',kai='kai',nora='nora',zoe='zoe',ben='ben',gran='grandma',mayor='mayor',lunch='lunchlady',theo='theo',lily='lily')
row={'leo':[0,1.6,0],'mia':[-4.3,0.4,0],'ben':[4.3,0.4,0],'zoe':[-9.6,-0.8,0],'lily':[9.6,-0.8,0]}
def growl(at,g=1.0): return ['growl',at,g]
b=[]
b.append(dict(set='school_front',place={'leo':[0,1.5,0],'mia':[-4.2,0,6],'ben':[4.2,0,-6],'gran':[-10.2,-1.5,6],'mayor':[10.2,-1.5,-6]},
 do=[D('leo','pose',0,pose=BELLY,face='worried',keep=True)]+[D(w,'fall',0.42+0.06*i,face='scream') for i,w in enumerate(['mia','ben','gran','mayor'])]+[F('leo','shock','w4')],
 sfx=[growl(0,1.2),['metal_heavy','w1',.4]],
 shots=[shot(['leo','mia','ben'],'medium','chest',0,0,kick=0.45,move='hold'),shot('leo','close','chest',12,'w4',punch='w7')]))
b.append(dict(set='park',place={'kai':[0,1,0],'gran':[-4.8,0.2,8],'mayor':[4.8,0.2,-8],'nora':[-10.4,-1,8]},
 do=[D('kai','pose','w4',pose=BELLY,face='worried',keep=True)]+[D(w,'fall','w10',face='shock') for w in ('gran','mayor')]+[D('nora','fall','w10+0.12',face='shock')],
 sfx=[growl('w6')],shots=[shot('kai','medium','chest',15,0),shot(['kai','gran','mayor'],'medium','chest',0,'w7',kick='w10')]))
b.append(dict(set='school_hall',place={'leo':[-9,0.6,-90],'nora':[-1.4,-2.2,0],'zoe':[3.8,-2.2,0],'lily':[9,-2.2,0],'kai':[14.2,-2.2,0]},
 do=[D('leo','walk',0,to=[-6.6,0.6]),D('leo','turn','w2',yaw=-35),D('leo','pose','w2+0.2',pose=BELLY,face='worried',keep=True)]+[D(w,'fall','w5+%.2f'%(0.14*i),face='scream') for i,w in enumerate(['nora','zoe','lily','kai'])],
 sfx=[growl('w1')],shots=[shot('leo','medium','chest',40,0),shot(['zoe','lily'],'medium','chest',20,'w3+0.1',kick='w5+0.2')]))
b.append(dict(set='cafeteria',place={'leo':[0,2.5,0],'lunch':[-4.9,1,6],'teach':[4.9,1,-6],'ben':[-10.3,0,6],'zoe':[10.3,0,-6]},
 do=[D('leo','pose',0,pose=BELLY,face='worried',keep=True)]+[D(w,'fall','w3',face='scream') for w in ('lunch','teach')]+[D(w,'fall','w3+0.15',face='scream') for w in ('ben','zoe')],
 sfx=[growl(0,1.3),['plate','w3',.7],['plate','w4',.6]],shots=[shot(['leo','lunch','teach'],'medium','chest',0,0,kick='w3')]))
b.append(dict(set='school_front',place={'leo':[0,2,0],'mia':[-3.8,0.2,-40],'teach':[3.8,0.2,40],'gran':[-7.2,0.8,-55],'mayor':[7.2,0.8,55]},
 do=[D(w,'point','w%d'%(1+i%3),xy=[0,2],face='angry') for i,w in enumerate(['mia','teach','gran','mayor'])]+[F('leo','worried')],
 shots=[shot(['leo','mia','teach'],'medium','chest',0,0),shot('leo','close','chest',0,'w5')]))
b.append(dict(set='dining_room',place={'mom':[4.6,1,20],'leo':[-1.6,1,-30]},props=[dict(prop='cereal_bowl',name='breakfast',on='dining_table',x=1.5,y=-4.2,scale=1.5)],
 do=[D('mom','point',0,xy=[-1.6,1],face='angry'),F('leo','worried')],shots=[shot(['mom','leo'],'medium','chest',0,0,punch='w2')]))
b.append(dict(set='driveway',place={'leo':[-1,-7,0],'mom':[3.6,-7.5,0]},props=[dict(prop='cereal_bowl',name='breakfast',pos=[1.6,-4.6,0])],
 do=[D('leo','run',0,to=[-5,7],stop=False),F('leo','shock','w1'),D('mom','shock','w2')],
 shots=[shot('leo','medium','chest',20,0,follow=True),shot(['mom','prop:breakfast'],'wide','chest',10,'w2')]))
photo=lambda: {**{k:list(v) for k,v in row.items()},'teach':[-9.5,8,-150]}
b.append(dict(set='school_front',place=photo(),do=[D('teach','hold',0,item='camera',arm='down')]+[F(w,'happy') for w in ('mia','ben','zoe','lily')]+[F('leo','worried'),D('mia','wave','w2')],
 shots=[shot(['leo','mia','ben'],'medium','chest',-8,0)]))
b.append(dict(set='school_front',place={'teach':[0,2,0]},do=[D('teach','hold',0,item='camera'),F('teach','joy'),D('teach','nod','w2')],
 shots=[shot('teach','medium','chest',12,0)]))
b.append(dict(set='school_front',place={k:list(v) for k,v in row.items()},do=[D('leo','pose','w0',pose=BELLY,face='shock',keep=True)]+[F(w,'worried','w2') for w in ('mia','ben')],sfx=[growl('w1',1.3)],
 shots=[shot('leo','close','chest',-10,0,punch='w2')]))
b.append(dict(set='school_front',place={k:list(v) for k,v in row.items()},do=[D('leo','pose',0,pose=BELLY,face='worried',keep=True)]+[D(w,'fall',0.17+0.05*i,face='scream') for i,w in enumerate(['mia','ben','zoe','lily'])],
 shots=[shot(['leo','mia','ben'],'medium','chest',8,0,kick=0.2)]))
b.append(dict(set='school_front',place={k:list(v) for k,v in row.items()},do=[D('leo','face',0,face='grin'),D('leo','pose','w2',pose=BELLY,face='shock',keep=True)]+[D(w,'pose',0,pose='both_arms_up',face='grin') for w in ('mia','ben')]+[D(w,'fall','w4+%.2f'%(0.06*i),face='scream') for i,w in enumerate(['mia','ben','zoe','lily'])],
 sfx=[['ui_toggle','w1',.7],growl('w2',1.3)],shots=[shot(['leo','mia','ben'],'medium','chest',0,0),shot(['leo','mia','ben'],'medium','chest',-25,'w3',kick='w4')]))
b.append(dict(set='school_front',place={'leo':[1.7,1,50],'mia':[-1.7,1,-50]},do=[D('mia','hold',0,item='pizza_slice',until='w2'),D('mia','give','w2',to='leo',item='pizza_slice'),F('leo','love','w3')],
 shots=[shot(['mia','leo'],'medium','chest',0,0,world_az=True)]))
b.append(dict(set='school_front',place={'leo':[0,1,0]},do=[D('leo','eat',0,item='pizza_slice',until='w2'),F('leo','love','w1'),F('leo','smug','w2')],shots=[shot('leo','medium','chest',-10,0)]))
b.append(dict(set='school_front',place={k:list(v) for k,v in row.items()},do=[D(w,'get_up',0.12+0.05*i,lying=True) for i,w in enumerate(['mia','ben','zoe','lily'])]+[F('leo','happy')]+[F(w,'happy','w3') for w in ('mia','ben','zoe','lily')]+[D('leo','wave','w3')],
 shots=[shot(['leo','mia','ben'],'medium','chest',10,0),shot(['leo','mia','ben'],'medium','chest',-10,'w3')]))
b.append(dict(set='school_front',place={**{k:list(v) for k,v in row.items()},'teach':[-10.5,8,-150]},do=[D(w,'pose','w1',pose='both_arms_up',face='joy',keep=True) for w in ('leo','mia','ben')]+[F('zoe','joy'),F('lily','joy'),D('teach','photo','w3',target=None)],
 shots=[shot(['leo','mia','ben'],'medium','chest',-12,0)]))
b.append(dict(set='school_front',place={k:list(v) for k,v in row.items()},do=[D('mia','pose','w0',pose=BELLY,face='worried',keep=True),F('leo','shock','w1')]+[F(w,'worried','w1') for w in ('ben','zoe','lily')]+[D(w,'fall','w3+%.2f'%(0.42+0.05*i),face='scream') for i,w in enumerate(['leo','ben','zoe','lily'])],
 sfx=[growl('w2',1.3)],shots=[shot('mia','close','chest',8,0,punch='w2'),shot(['leo','mia','ben'],'medium','chest',-8,'w3',kick='w3+0.45')]))
out('growl',C,b)

# ------------------------------------------------------------ 2. slushy
C=dict(mia='mia',jax='jax',tess='tess',ben='ben',kai='kai',rosa='rosa',leo='red',doc='doctor',dad='dad',milo='milo')
P1={"rarm.swing":125,"rarm.raise":-6,"head.nod":-14,"larm.swing":20}
P2={"rarm.swing":95,"larm.swing":120,"larm.raise":25,"head.nod":-8,"torso.pitch":-5}
P3={"rarm.swing":110,"larm.raise":60,"head.tilt":14,"torso.roll":6}
DR={"rarm.swing":108,"rarm.twist":10,"head.nod":-10}
DR2={"rarm.swing":122,"rarm.twist":14,"head.nod":-20}
def ice(w,pose,face='shock',cup=True,**k):
    r=[D(w,'pose',0,pose=pose,face=face,keep=True),D(w,'freeze',0,quiet=True,**k)]
    if cup: r.insert(0,D(w,'hold',0,item='slushy',arm='down'))
    return r
crowd={'jax':[-4.3,-0.5,10],'tess':[4.3,-0.5,-10],'ben':[-10.2,-2,15],'kai':[10.2,-2,-15]}
allice=lambda **k: ice('jax',P1,**k)+ice('tess',P2,'grin',**k)+ice('ben',P3,'dizzy',**k)+ice('kai',P1,'happy',**k)
b=[]
b.append(dict(set='park',place={'jax':[-9.5,-1.8,-90],'mia':[0.2,1.6,0],'tess':[5.4,1.0,-10],'ben':[-5.2,1.8,15],'kai':[9.6,-4.6,-15]},
 do=ice('jax',P1)+ice('tess',P2,'grin')+ice('ben',P3,'dizzy')+ice('kai',P1,'happy')+[D('jax','slide',0,dist=12.2,dur=1.5),D('mia','shock',0.15),D('mia','look','w4',turn=35),D('mia','look','w5',turn=-35)],
 sfx=[['freeze',0,.8]],shots=[shot('mia','wide','chest',0,0,move='hold'),shot('mia','close','chest',0,'w4')]))
b.append(dict(set='school_front',place={'leo':[0,1.5,0],'rosa':[4.4,0,25]},
 do=[D('leo','hold',0,item='slushy',arm='down'),D('leo','pose','w2',pose=DR,keep=True),D('leo','pose','w5',pose=DR2,keep=True),D('leo','pose','w7',pose=DR,keep=True),F('leo','joy','w3'),F('leo','shock','w8'),D('leo','freeze','w10'),D('rosa','shock','w10+0.15')],
 shots=[shot('leo','medium','chest',12,0),shot('leo','close','chest',-8,'w5'),shot(['leo','rosa'],'medium','chest',5,'w9',punch='w10')]))
line={'jax':[-9.2,0.5,-90],'tess':[-4.4,0.5,-90],'ben':[0.4,0.5,-90],'kai':[5.2,0.5,-90],'milo':[10,0.5,-90]}
b.append(dict(set='park',place=line,do=ice('jax',P1)+ice('tess',P2,'grin')+ice('ben',P3,'dizzy')+ice('kai',P1,'happy')+ice('milo',P2,'shock')+
 [D('jax','topple','w1',side=1,dur=.55)]+[D(w,'topple','w%s'%a,side=1,dur=.42) for w,a in (('tess','4'),('ben','5+0.15'),('kai','6+0.2'),('milo','7+0.25'))],
 contacts=[['jax','tess',0,'end'],['tess','ben',0,'end'],['ben','kai',0,'end'],['kai','milo',0,'end']],
 shots=[shot('jax','wide','chest',-62,0,world_az=False),shot('ben','wide','chest',-50,'w4',move='hold')]))
b.append(dict(set='doctor_office',place={'leo':[-2.2,0,0],'doc':[2.4,0.4,25]},do=ice('leo',P1,'shock',until='w6')+[D('doc','point','w2',xy=[-2.2,0],face='happy'),F('leo','joy','w5'),D('leo','hop','w6+0.2'),F('doc','joy','w6')],
 shots=[shot(['leo','doc'],'medium','chest',0,0),shot('leo','close','chest',8,'w5',punch='w6')]))
b.append(dict(set='park',place={**crowd,'mia':[0,2.5,0]},do=allice()+[F('mia','worried'),D('mia','point','w6',xy=[0,9],face='worried')],shots=[shot(['mia','jax','tess'],'medium','chest',0,0,amount=.5)]))
b.append(dict(set='park',place={**crowd,'mia':[0,2.5,0]},do=allice()+[F('mia','sad'),D('mia','pose','w3',pose='shrug',face='sad')],shots=[shot('mia','close','chest',-10,0)]))
b.append(dict(set='park',place={**crowd,'mia':[0,2.5,0]},do=allice()+[F('mia','joy'),D('mia','pose',0,pose='flex_r'),D('mia','hop','w1'),D('mia','pose','w2',pose='flex_l'),D('mia','hop','w3'),D('mia','pose','w4+0.1',pose='shrug',face='worried')],
 shots=[shot(['mia','jax','tess'],'medium','chest',8,0),shot(['jax','tess'],'medium','chest',0,'w4')]))
b.append(dict(set='park',place={**crowd,'mia':[0,2.5,0]},do=allice()+[D('mia','pose',0,pose='shrug',face='talk'),D('mia','wave','w2',face='grin'),D('mia','pose','w4+0.1',pose='facepalm',face='sad')],
 shots=[shot('mia','medium','chest',-12,0),shot(['jax','mia','tess'],'medium','chest',0,'w4')]))
b.append(dict(set='park',place={**crowd,'mia':[0,2.5,0]},do=allice()+[F('mia','worried'),D('mia','hold','w2',item='slushy',arm='down'),D('mia','pose','w5',pose=DR,keep=True),D('mia','pose','w7',pose=DR2,keep=True),F('mia','terror','w8')],
 shots=[shot('mia','medium','chest',15,0),shot('mia','close','chest',-8,'w5',punch='w8')]))
SILLY={"larm.swing":175,"larm.raise":-30,"rarm.raise":85,"rarm.swing":20,"head.tilt":24,"torso.roll":10,"lleg.raise":28,"lleg.swing":20}
b.append(dict(set='park',place={**crowd,'mia':[0,2.5,0]},do=allice()+[D('mia','hop',0),D('mia','pose','w1',pose=SILLY,face='dizzy',keep=True),D('mia','freeze','w2+0.25')],
 shots=[shot('mia','wide','chest',0,0,punch='w2'),shot('mia','close','chest',14,'w6')]))
b.append(dict(set='park',place={**crowd,'mia':[0,2.5,0]},do=ice('jax',P1,'joy',until='w3')+ice('tess',P2,'joy',until='w5')+ice('ben',P3,'joy',until='w6')+ice('kai',P1,'joy',until='w6')+ice('mia',SILLY,'dizzy',cup=False)+[D('jax','hop','w3+0.1'),D('tess','hop','w5+0.1'),D('ben','hop','w6+0.1'),D('kai','hop','w6+0.15')],
 shots=[shot('jax','close','chest',5,0,punch='w3'),shot(['mia','jax','tess'],'medium','chest',0,'w4')]))
b.append(dict(set='park',place={**crowd,'mia':[0,2.5,0]},do=ice('mia',SILLY,'dizzy',cup=False)+[D('jax','hop',0,face='joy'),D('tess','hop','w1'),F('jax','joy'),F('tess','joy'),D('jax','look','w3',turn=-40),D('tess','look','w3',turn=40),F('jax','worried','w3'),F('tess','worried','w3'),F('ben','joy'),F('kai','joy')],
 shots=[shot(['mia','jax','tess'],'medium','chest',8,0),shot('mia','close','chest',-8,'w3',punch='w4')]))
b.append(dict(set='park',place={'mia':[0,2.5,0],'dad':[-4.6,1.2,-15],'doc':[4.6,1.2,15]},do=ice('mia',SILLY,'dizzy',cup=False)+[F('dad','grin'),F('doc','grin'),D('dad','pose',0,pose='flex_r'),D('dad','hop','w2'),D('dad','pose','w3',pose='flex_l'),D('doc','pose','w1',pose='both_arms_up'),D('doc','hop','w4'),D('dad','pose','w6',pose='shrug',face='sad'),D('doc','pose','w7',pose='facepalm',face='sad')],
 shots=[shot(['mia','dad','doc'],'medium','chest',0,0),shot('mia','close','chest',6,'w6')]))
out('slushy',C,b)

# ------------------------------------------------------------ 3. next year
C=dict(leo='red',kai='kai',mia='mia',tess='tess',teach='teacher',ben='ben',zoe='zoe',theo='theo',mayor='mayor',gran='grandma',mom='mom',lunch='lunchlady')
b=[]
b.append(dict(set='school_front',place={'kai':[-8,1.8,-90],'leo':[7,-2.6,30]},do=[D('kai','run',0,to=[-0.6,1.5]),D('kai','wave','w3',face='joy'),D('kai','vanish','w5+0.25'),D('leo','wave','w2'),D('leo','shock','w6'),D('leo','look','w8',turn=35),D('leo','pose','w10',pose='shrug',face='worried')],
 sfx=[['whoosh',0,.6]],shots=[shot('kai','medium','chest',-55,0,follow=True),shot('kai','medium','chest',8,'w3',punch='w5+0.25'),shot('leo','medium','chest',-10,'w7')]))
b.append(dict(set='school_hall',place={'tess':[-2,0.6,-20],'theo':[2.4,0.6,20]},do=[D('tess','wave','w3',face='talk'),D('tess','vanish','w7'),D('theo','shock','w7+0.15')],life=[2,1],shots=[shot('tess','medium','chest',5,0),shot(['tess','theo'],'medium','chest',0,'w4',punch='w7')]))
cls={'mia':[-3.8,1.6,0],'ben':[3.8,1.6,0],'zoe':[-8.2,0.6,0],'theo':[8.2,0.6,0],'leo':[13,1.0,20]}
b.append(dict(set='school_hall',place={**cls,'teach':[0,-2.6,0]},do=[D('teach','wave','w2',face='happy')]+[F(w,'happy') for w in cls]+[D('mia','hop','w5')],shots=[shot(['teach','mia','ben'],'medium','chest',0,0)]))
b.append(dict(set='school_hall',place={**cls,'teach':[0,-2.6,0]},do=[D(w,'wave',0.08*i,face='joy') for i,w in enumerate(['mia','ben','zoe','theo'])]+[D(w,'vanish','w%s'%a) for w,a in (('teach','3+0.1'),('mia','3+0.2'),('ben','4'),('zoe','4+0.15'),('theo','5'))]+[D('leo','shock','w4+0.2')],
 shots=[shot(['mia','ben','teach'],'medium','chest',0,0,punch='w4'),shot('leo','medium','chest',10,'w5')]))
b.append(dict(set='cafeteria',place={'leo':[0,2,0]},do=[D('leo','hold',0,item='tray'),D('leo','look','w2',turn=45),D('leo','look','w4',turn=-45),F('leo','worried')],shots=[shot('leo','wide','high',15,0)]))
b.append(dict(set='school_front',look='dusk',place={'leo':[3.4,1,25],'mayor':[-1.4,1,-20]},do=[D('mayor','wave',0,face='happy'),D('mayor','vanish','w3'),D('leo','shock','w3+0.1')],shots=[shot(['mayor','leo'],'medium','chest',0,0,punch='w3')]))
b.append(dict(set='driveway',place={'leo':[0,3,0],'mom':[4.4,0.5,20]},do=[D('leo','pose',0,pose='hands_on_face',face='worried',keep=True),D('mom','wave','w1',face='happy'),D('mom','vanish','w5')],shots=[shot(['leo','mom'],'medium','chest',0,0),shot('leo','close','chest',-8,'w3')]))
b.append(dict(set='park',place={'leo':[-2.2,3,0]},props=[dict(prop='swing_set',name='swing',pos=[0,0,0])],do=[D('leo','sit',0,on='swing1',face='joy')],shots=[shot('leo','wide','chest',12,0)]))
b.append(dict(set='dining_room',place={'leo':[0,1,0]},props=[dict(prop='pizza_box',name='pizza',on='dining_table',x=x,y=-4.6) for x in (-3.4,3.4)],do=[D('leo','hold',0,item='pizza_box',until='w2'),D('leo','eat','w2',item='pizza_slice'),F('leo','love')],shots=[shot('leo','medium','chest',8,0)]))
b.append(dict(set='school_hall',place={'leo':[7,0.5,90]},do=[D('leo','run',0,to=[-6,0.5],stop=False),F('leo','joy')],shots=[shot('leo','wide','chest',-55,0,follow=True)]))
b.append(dict(set='school_hall_night',place={'leo':[0,0.5,0]},do=[D('leo','sit',0,on='floor',face='sad')],shots=[shot('leo','wide','high',10,0)]))
b.append(dict(set='school_front',look='night',place={'leo':[0,1.5,0]},do=[D('leo','sit',0,on='floor',face='sad'),D('leo','look','w5',nod=-18)],shots=[shot('leo','medium','chest',-15,0)]))
b.append(dict(set='school_front',look='night',place={'leo':[0,1.5,0]},do=[F('leo','shock'),D('leo','hop','w0'),D('leo','hop','w1'),D('leo','pose','w2',pose='both_arms_up',face='joy',keep=True)],
 signs=[dict(text='3',pos=[0,1.5,7.6],show=0,hide='w1',size=1.5),dict(text='2',pos=[0,1.5,7.6],show='w1',hide='w2',size=1.5),dict(text='1',pos=[0,1.5,7.6],show='w2',size=1.5)],shots=[shot('leo','wide','chest',0,0,move='hold')]))
b.append(dict(set='school_front',look='night',place={'leo':[0,3,0],'mia':[-5.0,0.5,0],'teach':[5.0,0.5,0],'kai':[-10,-0.5,0],'mayor':[9,-0.5,0],'mom':[0,-2.6,0]},
 do=[D('leo','pose',0,pose='both_arms_up',face='joy')]+[D(w,'show',a) for w,a in (('mia','w3'),('teach','w4'),('kai','w4+0.2'),('mayor','w5'),('mom','w5+0.2'))]+[D(w,'drop',a,height=15,time=0.6,face='joy') for w,a in (('mia','w5'),('teach','w6'),('kai','w6+0.25'),('mayor','w7'),('mom','w7+0.3'))]+[D('leo','shock','w5+0.1')],
 shots=[shot('leo','medium','chest',0,0),shot('leo','wide','chest',0,'w3',kick='w5',move='hold')]))
b.append(dict(set='school_front',look='night',place={'leo':[1.3,2,50],'mia':[-1.3,2,-50],'teach':[7,-0.5,15],'kai':[-7,-0.5,-15]},do=[F('leo','joy'),D('leo','hug','w5',to='mia',face='joy'),D('kai','hop','w3'),D('teach','wave','w2')],shots=[shot('mia','medium','chest',40,0),shot('leo','medium','chest',-35,'w3')]))
b.append(dict(set='school_front',look='night',place={'leo':[0,2.5,0],'mia':[-4.2,0.5,-20],'teach':[4.4,0.5,20]},do=[F('mia','happy'),D('leo','wave','w3',face='joy'),D('leo','vanish','w6+0.35'),D('mia','shock','w6+0.45'),F('teach','shock','w6+0.45')],shots=[shot('leo','medium','chest',-8,0),shot(['leo','mia','teach'],'medium','chest',0,'w4',punch='w6+0.35')]))
out('next_year',C,b)
