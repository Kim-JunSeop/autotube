from lib import *
C=dict(jax='jax',nora='nora',leo='red',mia='mia',teach='teacher',kai='kai',zoe='zoe',theo='theo',lily='lily',tess='tess',milo='milo',ben='ben',gran='grandma',mayor='mayor',mom='mom',dad='dad',lunch='lunchlady',doc='doctor',rosa='rosa',remy='remy',skye='skye')
b=[]
SNAG={"arms.swing":[70,70],"arms.raise":[34,34],"legs.raise":[8,8]}
def snap(l,r,at,off,x=0.0,y=0.0,dy=0.0):
    """two people are dragged together at `at` from `off` studs apart (each) -> do list"""
    a=at if isinstance(at,(int,float)) else at
    return [D(l,'yank',a,**{'from':[off,dy,0]},dur=.2,air_face='shock'),D(r,'yank',a,**{'from':[-off,dy,0]},dur=.2,air_face='shock',quiet=True),
            P(l,SQ_L,'pain',plus(a,.02)),P(r,SQ_R,'pain',plus(a,.02))]
def lean(l,r,at,until=None,roll=8,wob=4):
    k={} if until is None else {'until':until}
    return [D(l,'tilt',at,roll=-roll,wob=wob,**k),D(r,'tilt',at,roll=roll,wob=wob,**k)]
# 0 "They both said hi. Now they're stuck."
t_do,t_goo=tug('jax','nora','w4','w6+0.1',y=2.6,d=.75)
b.append(dict(set='school_hall',place=dict(jax=[0.98,2.6,-14],nora=[-0.98,2.6,14],leo=[4.3,-0.4,22],mia=[-4.3,-0.4,-22],teach=[0.0,-3.6,0]),life=[2,1],
 do=[P('jax',WAVE_R,'joy'),P('nora',WAVE_L,'joy'),P('jax',{"rarm.raise":-6,"rarm.swing":150,"head.tilt":-6},'joy',.05),P('nora',{"larm.raise":-6,"larm.swing":150,"head.tilt":6},'joy',.05),P('jax',WAVE_R,'joy',.28),P('nora',WAVE_L,'joy',.28)]
  +snap('jax','nora',.67,1.5)+lean('jax','nora',.65,'w4')+t_do+lean('jax','nora','w6+0.12')
  +[F('leo','happy'),F('mia','happy'),F('teach','happy'),P('leo','hands_on_head','shock',0.78),P('mia','hands_on_head','shock',0.8),P('teach','both_arms_up','shock',0.82)],
 props=t_goo,contacts=[['jax','nora',0,'end']],bursts=[dict(at=0.67,pos=[0,3.8,5.0],radius=2.6,n=13,frames=6),dict(at='w6+0.2',pos=[0,3.8,5.0],radius=2.4,n=11,frames=5)],sfx=[['boing','w4',.5],['punch','w6+0.2',.6]],
 frames=[fr('h',0,2.2,9.3,top=5.8,at=.39)],shots=[sh('h',kick=0.67,punch='w6+0.2')],cap_y=.69))
# 1 "In this town, matching words are glue."
b.append(dict(set='park',place=dict(gran=[0.98,2.0,-14],mayor=[-0.98,2.0,14],lily=[5.4,-1.0,20],theo=[-5.4,-1.0,-20]),
 do=[P('gran',{},'happy'),P('mayor',{},'happy'),P('gran',WAVE_R,'happy','w1'),P('mayor',WAVE_L,'happy','w1+0.05'),F('gran','talk','w3'),F('mayor','talk','w3'),F('gran','joy','w4'),F('mayor','joy','w4')]
  +snap('gran','mayor','w6+0.08',2.0)+lean('gran','mayor','w6+0.06')+[F('lily','happy'),F('theo','happy'),P('lily','hands_on_head','shock','w6+0.15'),P('theo','hands_on_head','shock','w6+0.15')],
 signs=[dict(text='HELLO!',pos=[2.75,2.3,7.2],show='w3',hide='w6+0.05',size=.56),dict(text='HELLO!',pos=[-2.75,2.3,7.2],show='w3',hide='w6+0.05',size=.56,sfx='tick')],
 contacts=[['gran','mayor',0,'end']],bursts=[dict(at='w6+0.08',pos=[0,3.2,5.0],radius=2.8,n=13,frames=6)],
 frames=[fr('h',0,1.6,11.4,top=5.8,ground=.735),fr('g',0,1.8,8.4,top=5.8,at=.38)],shots=[sh('h',move='push',amount=.12),sh('g','w6-0.04',kick='w6+0.08')],cap_y=.70))
# 2 "Then our whole class said good morning."
cls=dict(leo=[6.0,3.0,-14],mia=[3.1,4.2,-8],kai=[-3.1,4.2,8],zoe=[-6.0,3.0,14],theo=[5.0,-1.2,-10],lily=[-5.0,-1.2,10],jax=[0,-2.6,0],nora=[2.6,-4.6,-4],tess=[-2.6,-4.6,4],teach=[0,5.4,0])
R2=dict(leo=[2.9,-1.5,-20,8],mia=[1.2,-2.3,-6,-4],kai=[-1.3,-2.2,10,6],zoe=[-3.0,-1.3,24,-8],theo=[3.4,1.3,-60,0],lily=[-3.4,1.4,66,0],jax=[1.6,3.0,-150,0],nora=[-1.6,3.0,160,0],tess=[-0.7,0.9,-24,0],teach=[1.0,1.2,12,0])
b.append(dict(set='classroom',look=dict(desk_x=[-15,-10,10,15]),place=cls,
 ball=dict(c=[0,-1.0],r=3.9,z=5.45,n=0,core_r=.72,members={k:dict(p=v[:2],roll=v[2],yaw=v[3],join='w6+0.2',dur=.28,peak=2.2) for k,v in R2.items()}),
 do=[F(w,'happy') for w in cls]+[P(w,WAVE_R if i%2 else WAVE_L,'joy','w4+%.2f'%(.03*i)) for i,w in enumerate(cls)]+[P(w,[PANIC,{"arms.raise":[100,40]},{"arms.swing":[150,150]},{"arms.raise":[40,90]}][i%4],['scream','shock','worried','pain','dizzy'][i%5],'w6-0.04') for i,w in enumerate(cls)],
 bursts=[dict(at='w6+0.2',pos=[0,3.8,5.0],radius=4.6,n=18,frames=6)],sfx=[['whoosh','w6-0.05',1.0],['punch','w6+0.2',1.0],['boing','w6+0.24',.6],['ui_pop','w6+0.28',.5]],
 frames=[fr('h',0,1.6,12.6,top=5.8,ground=.72),fr('b',0,1.0,11.2,top=10.6,at=.22)],shots=[sh('h',move='push',amount=.15),sh('b','w6+0.02',kick='w6+0.2')],cap_y=.70))
# 3 "Then Zoe had a birthday. And everybody sang."
pty=dict(zoe=[1.75,2.6,-10],mom=[4.3,0.2,16],dad=[-4.5,0.2,-16],gran=[6.6,2.8,24],mayor=[-6.6,2.8,-24],lunch=[2.1,-2.4,6],doc=[-1.6,-2.4,-6],rosa=[6.6,-2.2,16],remy=[-6.6,-2.2,-16])
R3=dict(zoe=[0.2,-1.9,6,0],mom=[2.7,-2.5,-16,-6],dad=[-2.7,-2.4,18,6],gran=[4.9,-0.7,-60,-10],mayor=[-4.9,-0.6,64,10],lunch=[2.4,1.7,-30,0],doc=[-2.2,1.8,28,0],rosa=[3.2,4.3,-150,0],remy=[-3.2,4.3,150,0])
SING={"arms.swing":[60,60],"arms.raise":[44,44],"head.nod":-14}
b.append(dict(set='park',place=pty,props=[dict(prop='birthday_table',name='birthday',pos=[-1.55,2.3,0],scale=.86,yaw=8),dict(prop='balloons',name='balloons',pos=[6.6,-4.6,0]),dict(prop='balloons',name='balloons2',pos=[-6.4,-4.6,0],yaw=50)],
 ball=dict(c=[0,-4.6],r=5.6,z=6.0,n=11,seed=9,core_r=.78,join='w7+0.34',crowd=[-6.4,2,17],face='joy',members={k:dict(p=v[:2],roll=v[2],yaw=v[3],join='w7+0.34',dur=.3,peak=2.4) for k,v in R3.items()}),
 do=[P('zoe',{"arms.swing":[60,60],"arms.raise":[60,60]},'joy'),J('zoe',.05,.9,.34,{"arms.swing":[165,165],"arms.raise":[-36,-36]},'joy'),J('zoe',.55,.9,.34,{"arms.swing":[165,165],"arms.raise":[-36,-36]},'love'),P('zoe',{"arms.swing":[100,100],"arms.twist":[40,40],"head.tilt":8},'blushing','w5')]
  +[x for i,w in enumerate(pty) if w!='zoe' for x in (F(w,'happy'),P(w,SING,'talk','w5+%.2f'%(.04*i)),D(w,'tilt','w5',wob=6,until='w7+0.06'),F(w,'joy','w6+%.2f'%(.1*(i%3))),F(w,'talk','w7'))]
  +[P(w,[PANIC,{"arms.raise":[100,40]},{"arms.raise":[40,90]}][i%3],['scream','shock','pain','cry'][i%4],'w7+0.08') for i,w in enumerate(pty)],
 bursts=[dict(at='w7+0.34',pos=[0,1.6,6.0],radius=5.6,n=20,frames=6)],sfx=[['rise','w5',.5],['sparkle','w4',.5]],
 frames=[fr('z',0.1,2.4,7.6,top=5.9,ground=.73),fr('h',0,0.2,14.4,top=6.0,ground=.66),fr('b',0,-1.6,14.0,top=12.4,at=.20)],shots=[sh('z',move='push',amount=.12),sh('h','w5-0.04',height='high',move='push',amount=.1),sh('b','w7+0.1',kick='w7+0.36')],cap_y=.70))
# 4 "By three o'clock, the blob was bigger than the bus."
b.append(dict(set='school_front',place=dict(skye=[4.4,4.0,60],milo=[0.4,5.6,60],ben=[8.6,6.2,60]),parked_bus=[1.0,-13.4,0],
 ball=dict(c=[0,-1.2],r=8.4,z=8.8,n=42,seed=6,x=[['w0',-15.5],['w8',-1.0],['w9+0.5',0.6]],members={}),
 do=[D('skye','run',0,to=[17,4.0],stop=False),D('milo','run',0,to=[13.5,5.6],stop=False),D('ben','run',0,to=[21,6.2],stop=False)]+Fs('scream','pre','skye','milo','ben'),
 sfx=[['boom','w3-0.05',.4],['boom','w7-0.02',.6],['metal_heavy','w9+0.3',.8]],
 frames=[fr('h',0,-1,23.5,top=17.6,ground=.725)],shots=[sh('h',kick='w6',move='push',amount=.08)],cap_y=.765))
# ---- the giant ball at rest behind everyone
M=dict(leo=dict(p=[0.0,-3.4],roll=4),mia=dict(p=[3.7,-2.6],roll=-14,yaw=-8),kai=dict(p=[-3.7,-2.5],roll=16,yaw=8),teach=dict(p=[0.3,1.9],roll=-8),lily=dict(p=[4.3,2.1],roll=-64),theo=dict(p=[-4.2,2.2],roll=58),zoe=dict(p=[1.9,5.0],roll=-140),jax=dict(p=[-2.2,5.1],roll=150))
FM=dict(leo='worried',mia='scream',kai='dizzy',teach='angry',lily='cry',theo='shock',zoe='pain',jax='scream')
PM=dict(leo={"arms.raise":[52,52]},mia={"arms.raise":[70,70]},kai={"arms.raise":[60,20]},teach={"arms.raise":[70,70]},lily={"arms.raise":[40,84]},theo={"arms.raise":[80,40]},zoe={"arms.raise":[96,96]},jax={"arms.raise":[18,60],"arms.swing":[30,60]})
def big(mem=None,n=30,drop=(),**k):
    m={w:dict(v) for w,v in M.items() if w not in drop}
    for w,v in (mem or {}).items(): m[w].update(v)
    return dict(c=[0,-3.0],r=7.6,z=7.9,n=n,seed=3,clear=2.3,members=m,**k)
stand=lambda ex=None,drop=(): {**{w:[0,0,0] for w in M if w not in drop},**(ex or {})}
pose0=lambda *skip: [P(w,PM[w],FM[w]) for w in M if w not in skip]
# 5 "There's only one way out. Say something nobody else would say."
b.append(dict(set='school_front',place=stand(dict(dad=[-6.0,5.0,-150],mom=[6.0,5.2,150])),ball=big(),
 do=pose0()+[P('dad','hands_on_head','worried'),P('mom','hands_on_head','worried'),D('mom','hop','w2'),D('dad','hop','w3'),F('leo','sus','w4'),P('leo',{"rarm.swing":176,"rarm.raise":2,"larm.raise":40},'evil','w7'),F('mia','sus','w8'),F('kai','sus','w8')],
 frames=[fr('h',0,-1,17.5,top=15.8,ground=.735),fr('l',0,3.0,8.6,top=7.0,at=.36)],shots=[sh('h',move='push',amount=.12),sh('l','w5-0.05',move='push',amount=.2)],sfx=[['ding','w7',.6]],cap_y=.735))
# 6 "Mia said, I love Mondays. Pop."
b.append(dict(set='school_front',place=stand(dict(mia=[2.9,6.0,-6])),ball=big(dict(mia=dict(leave='w5',dur=.32,peak=1.5,spin=-346))),
 do=pose0('mia')+[P('mia',{"arms.raise":[30,30]},'sus'),F('mia','talk','w2'),P('mia',{"arms.swing":[56,56],"arms.twist":[50,50],"head.tilt":14},'love','w3'),F('mia','joy','w4'),P('mia',{"arms.swing":[165,165],"arms.raise":[-40,-40]},'joy','w5')]+Fs('shock','w5+0.1','leo','kai','lily','theo')+[F('teach','sus','w4')],
 frames=[fr('m',2.3,3.4,9.4,top=8.0,at=.33)],shots=[sh('m',move='push',amount=.08,punch='w5')],cap_y=.745))
# 7 "Kai said, more broccoli please. Pop."
b.append(dict(set='school_front',place=stand(dict(kai=[-2.9,6.0,6],mia=[5.0,5.4,18],theo=[-7.4,4.6,14],jax=[1.2,6.6,0])),ball=big(dict(kai=dict(leave='w5',dur=.32,peak=1.5,spin=344),theo=dict(leave='w5+0.4',dur=.36,peak=2.0),jax=dict(leave='w5+0.62',dur=.36,peak=2.0)),drop=('mia',)),
 do=pose0('mia','kai')+[F('mia','joy'),P('mia','hips'),D('kai','hold','pre',item='broccoli',arm='down'),P('kai',{"rarm.raise":62,"rarm.swing":58,"larm.raise":24},'worried'),F('kai','pain','w2'),P('kai',{"rarm.raise":78,"rarm.swing":46,"larm.raise":40},'pain','w3'),F('kai','cry','w4'),P('kai',{"rarm.swing":165,"rarm.raise":-30,"larm.raise":70},'joy','w5')]+Fs('shock','w5+0.1','leo','lily')
  +[P(w,{"arms.swing":[165,165],"arms.raise":[-40,-40]},'joy',a) for w,a in (('theo','w5+0.4'),('jax','w5+0.62'))],
 frames=[fr('m',-2.3,3.4,9.4,top=8.0,at=.33),fr('w',0,1.0,15.0,top=12.6,ground=.73)],shots=[sh('m',move='push',amount=.08,punch='w5'),sh('w','w5+0.36')],cap_y=.745))
# 8 "Soon it was just me, stuck to my teacher."
free=dict(mia=[4.3,-0.2,16],kai=[-4.3,-0.2,-16],zoe=[7.6,-3.0,18],theo=[-7.6,-3.0,-18],lily=[2.3,-3.4,6],jax=[-2.3,-3.4,-6])
duo=dict(leo=[0.98,3.0,-12],teach=[-0.98,3.0,12])
t8,g8=tug('leo','teach','w5+0.04','w8+0.22',y=3.0,d=.8,fl='pain',fr_='furious')
LP=['both_arms_up',{"larm.swing":92,"larm.twist":-12},{"arms.swing":[60,60],"torso.pitch":14},'both_arms_up',{"arms.swing":[60,60],"torso.pitch":14},'hips']
laugh=lambda at: [x for i,w in enumerate(free) for x in (P(w,LP[i],'joy'),J(w,at+.09*i,.5,.26,LP[i],'joy'),J(w,at+.6+.09*i,.5,.26,LP[i],'joy'),D(w,'tilt',0,wob=4))]
b.append(dict(set='school_front',place={**free,**duo},contacts=[['leo','teach',0,'end']],props=g8,
 do=[P('leo',SQ_L,'worried'),P('teach',{**SQ_R,"larm.raise":40},'angry')]+lean('leo','teach',0,'w5+0.04',roll=8,wob=3)+[F('leo','sad','w3')]+t8+lean('leo','teach','w8+0.3',roll=8,wob=4)+laugh(.05),
 bursts=[dict(at='w8+0.31',pos=[0,4.2,5.0],radius=2.4,n=11,frames=5)],sfx=[['sad','w5',.5],['boing','w5+0.04',.5],['punch','w8+0.31',.7]],
 frames=[fr('h',0,1.8,10.4,top=5.8,ground=.73),fr('d',0,3.0,6.8,top=5.8,at=.37)],shots=[sh('h',move='push',amount=.12),sh('d','w5-0.05',punch='w8+0.31')],cap_y=.70))
# 9 "So I said, can we have more homework?"
AP={"arms.raise":[84,84],"arms.swing":[10,10]}
b.append(dict(set='school_front',place={**free,**duo},contacts=[['leo','teach',0,'end']],
 do=[P('leo',{"rarm.swing":172,"rarm.raise":4,"larm.raise":10,"head.tilt":-8},'smug'),P('teach',{**SQ_R,"larm.raise":40},'angry')]+lean('leo','teach',0,'w7+0.5',roll=8,wob=2)
  +[F('leo','talk','w3'),F('leo','grin','w6'),F('teach','shock','w6'),P('teach',{"arms.swing":[100,100],"arms.twist":[44,44]},'love','w7+0.1'),D('leo','hold','w5',item='homework_up',arm='down')]
  +[x for i,w in enumerate(free) for x in (F(w,'happy'),P(w,'hands_on_head','terror','w7+%.2f'%(.12+.04*i)))]
  +[J('leo','w7+0.5',1.4,.36,AP,'joy',by=(1.5,.4,0)),J('teach','w7+0.5',1.4,.36,AP,'joy',by=(-1.5,.4,0)),P('leo',{"arms.swing":[165,165],"arms.raise":[-40,-40]},'joy','w7+0.9'),P('teach',{"arms.swing":[165,165],"arms.raise":[-40,-40]},'joy','w7+0.92')],
 bursts=[dict(at='w7+0.5',pos=[0,4.2,4.6],radius=2.8,n=13,frames=6)],sfx=[['ui_pop','w7+0.5',1.0],['boing','w7+0.52',.6],['ding','w3',.4]],
 frames=[fr('d',0,3.0,6.4,top=6.0,at=.37),fr('h',0,1.6,10.4,top=5.8,ground=.73)],shots=[sh('d',move='push',amount=.2),sh('h','w7-0.05',punch='w7+0.1',kick='w7+0.5')],cap_y=.70))
# 10 "And the whole class yelled, no!"
kids=dict(mia=[2.2,4.4,-4],kai=[-2.2,4.4,4],zoe=[6.0,3.4,-10],theo=[-6.0,3.4,10],lily=[4.3,1.2,-6],jax=[-4.3,1.2,6],nora=[0,1.4,0],tess=[8.6,-0.4,-12],milo=[-8.6,-0.4,12])
R9=dict(mia=[2.7,-3.0,-12,-6],kai=[-2.7,-2.9,14,6],zoe=[5.3,-0.6,-56,-10],theo=[-5.3,-0.5,60,10],lily=[2.9,1.2,-28,0],jax=[-2.9,1.3,30,0],nora=[0,-0.6,8,0],tess=[4.4,4.2,-140,0],milo=[-4.4,4.2,146,0])
b.append(dict(set='school_front',place=kids,
 ball=dict(c=[0,-3.0],r=6.6,z=6.9,n=18,seed=11,join='w5+0.38',crowd=[-1.6,3,17],face='terror',crowd_pose=YELL,crowd_at='w4',crowd_face='furious',members={k:dict(p=v[:2],roll=v[2],yaw=v[3],join='w5+0.38',dur=.3,peak=2.4) for k,v in R9.items()}),
 do=[x for i,w in enumerate(kids) for x in (P(w,'hands_on_head','terror'),P(w,{"arms.swing":[30,30],"arms.raise":[24,24],"torso.pitch":-12},'furious','w2+%.2f'%(.03*i)),P(w,YELL,'furious','w4+%.2f'%(.02*i)),F(w,'scream','w5'),P(w,[PANIC,{"arms.raise":[100,40]},{"arms.raise":[40,90]}][i%3],['shock','scream','worried','pain','cry'][i%5],'w5+0.16'))],
 signs=[dict(text='NO!',pos=[0,5.2,8.7],show='w5',hide='w5+0.3',size=1.6,color='#ef4444')],bursts=[dict(at='w5+0.38',pos=[0,2.8,7],radius=6,n=20,frames=6)],
 frames=[fr('h',0,3.6,10.6,top=6.2,ground=.74),fr('b',0,-1,15.6,top=14.2,ground=.735)],shots=[sh('h',move='push',amount=.22),sh('b','w5+0.18',kick='w5+0.38')],cap_y=.70))
# 11 "They all said no. Now they're stuck."  ... and then Leo and the teacher both say "phew"
RELIEF={"arms.swing":[24,24],"arms.raise":[16,16],"torso.pitch":14,"head.nod":10}
b.append(dict(set='school_front',place={**{w:[0,0,0] for w in kids},'leo':[0.98,6.0,-12],'teach':[-0.98,6.0,12]},contacts=[['leo','teach',0,'end']],
 ball=dict(c=[0,-3.4],r=6.6,z=6.9,n=18,seed=11,clear=2.3,x=[['w0',-0.8],['w4',0.8],['w6',-0.6],['w6+1.4',0.4]],members={k:dict(p=v[:2],roll=v[2],yaw=v[3]) for k,v in R9.items()}),
 do=[P(w,[PANIC,{"arms.raise":[100,40]},{"arms.raise":[40,90]}][i%3],['shock','scream','worried','pain','cry'][i%5]) for i,w in enumerate(kids)]
  +[J('leo','pre',0,.05,{"arms.raise":[44,44],"arms.twist":[-27,-27],"head.tilt":14},'smug',by=(2.2,0,0),start=(2.2,0,0)),J('teach','pre',0,.05,{"arms.raise":[44,44],"arms.twist":[-27,-27],"head.tilt":-14},'grin',by=(-2.2,0,0),start=(-2.2,0,0)),
    F('leo','happy','w5'),F('teach','happy','w5'),P('leo',RELIEF,'talk','w6+0.4'),P('teach',RELIEF,'talk','w6+0.4'),
    J('leo','w6+0.92',.3,.16,SNAG,'shock',start=(2.2,0,0)),J('teach','w6+0.92',.3,.16,SNAG,'shock',start=(-2.2,0,0)),P('leo',SQ_L,'pain','w6+1.1'),P('teach',SQ_R,'pain','w6+1.1')]+lean('leo','teach','w6+1.06',roll=8,wob=6),
 signs=[dict(text='PHEW!',pos=[2.45,6.2,7.0],show='w6+0.42',hide='w6+0.94',size=.52),dict(text='PHEW!',pos=[-2.45,6.2,7.0],show='w6+0.42',hide='w6+0.94',size=.52,sfx='tick')],
 bursts=[dict(at='w6+1.08',pos=[0,7.4,5.0],radius=2.8,n=14,frames=7)],sfx=[['whoosh','w6+0.9',.8],['punch','w6+1.08',1.0],['boing','w6+1.1',.6]],
 frames=[fr('b',0,0,14.6,top=14.0,ground=.74),fr('p',0,5.6,9.4,top=5.9,ground=.76)],shots=[sh('b',move='push',amount=.10),sh('p','w6+0.2',kick='w6+1.08')],cap_y=.77))
out('stuck',C,b,dict(lines=['THEY BOTH','SAID "HI"'],until=1.95))
