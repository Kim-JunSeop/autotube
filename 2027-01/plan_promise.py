from lib import *
C=dict(dad='dad',mom='mom',leo='red',teach='teacher',gran='grandma',mayor='mayor',kai='kai',zoe='zoe',theo='theo',tess='tess',milo='milo',lily='lily',mia='mia',ben='ben',jax='jax',lunch='lunchlady',nora='nora')
b=[]
# 0  "My dad is a donut."
b.append(dict(set='kitchen',place=dict(dad=[0,1.6,0],mom=[-4.3,1.4,-20],leo=[4.3,1.4,20]),wear=dict(dad='donut'),
 do=[D('dad','launch',0,by=[0,0,0],peak=1.5,dur=0.46,pose=PANIC,face='scream'),D('dad','launch',0.62,by=[0,0,0],peak=1.1,dur=0.4,pose={"arms.raise":[100,40],"arms.swing":[12,40]},face='scream'),
     P('dad',{"arms.raise":[36,104],"arms.swing":[30,10]},'scream',0.34),P('dad',{"arms.raise":[92,58],"arms.swing":[10,30]},'scream',1.0),D('dad','tilt',0,wob=6),
     P('mom','hands_on_head','scream'),P('leo','hands_on_head','shock'),D('mom','backwards',0.05,dist=3.0,dur=0.6),D('leo','backwards',0.05,dist=3.0,dur=0.6)],
 sfx=[['boing',0.02,.6],['boing',0.62,.4]],frames=[fr('h',0,1.2,10.6,top=6.6,at=.37)],shots=[sh('h',kick=0.05)],cap_y=.70))
# 1  "In this town, you become the promise you break."
b.append(dict(set='park',place=dict(gran=[0,1.6,0],mayor=[-4.4,0.4,-18],theo=[4.4,0.4,18]),
 do=[D('gran','hold',0,item='cookie',until='w8+0.16',arm='down'),P('gran',{"rarm.swing":70,"rarm.twist":12,"head.nod":10},'worried','pre'),D('gran','look','w2',turn=30),D('gran','look','w3+0.2',turn=-30),
     P('gran',{"rarm.swing":118,"rarm.twist":20,"head.nod":-4},'love','w5'),D('gran','become','w8+0.16',item='cookie'),P('gran',PANIC,'scream','w8+0.16'),F('mayor','sus'),F('theo','happy'),
     P('mayor','both_arms_up','shock','w8+0.22'),P('theo','hands_on_head','scream','w8+0.22'),D('mayor','backwards','w8+0.24',dist=1.4,dur=.3),D('theo','backwards','w8+0.24',dist=1.4,dur=.3)],
 signs=[dict(text='NO COOKIES',over='gran',z=7.0,show=0.05,hide='w8+0.16',size=.72)],
 frames=[fr('h',0,1.4,10.2,top=5.9,at=.40),fr('g',0,1.4,6.9,top=5.9,at=.38)],shots=[sh('h'),sh('g','w5',move='push',amount=.2),sh('h','w8+0.06',kick='w8+0.16')],cap_y=.72))
# 2  "He promised to quit donuts. He lasted nine minutes."
b.append(dict(set='kitchen',place=dict(dad=[0,1.6,0],mom=[-4.3,0.6,-20],leo=[4.3,0.6,20]),props=[dict(prop='donut_box',name='donuts',on='kitchen_table',x=2.6,y=-4.6,scale=1.0)],
 do=[P('dad',OATH,'smug','pre'),F('mom','happy'),F('leo','joy'),P('mom','both_arms_up','joy','w1'),P('leo','both_arms_up','joy','w1+0.1'),
     D('dad','hold','w5-0.1',item='donut',until='w7',arm='down'),P('dad',{"rarm.swing":122,"rarm.twist":26,"head.nod":-2},'love','w5'),P('dad',{"rarm.swing":104,"rarm.twist":26,"head.nod":8},'joy','w6'),
     P('mom','hips','angry','w5'),P('leo','facepalm','sad','w5'),D('dad','become','w7+0.05',item='donut'),P('dad',PANIC,'shock','w7+0.05'),
     P('mom',FLUNG,'scream','w7+0.08'),P('leo',FLUNG,'scream','w7+0.08'),D('mom','launch','w7+0.08',by=[-0.9,-1.0,0],peak=1.8,dur=.5,pose=FLUNG,face='scream'),D('leo','launch','w7+0.08',by=[0.9,-1.0,0],peak=1.8,dur=.5,pose=FLUNG,face='scream')],
 signs=[dict(text='NO DONUTS',over='dad',z=7.2,show=0.05,hide='w5-0.05',size=.82)],
 fireworks=[dict(at='w7+0.05',pos=[0,-1.6,5.2],color="#ff7ab8",radius=6.4,n=26,size=0.8,gain=.7),dict(at='w7+0.05',pos=[0,-1.6,5.2],color="#ffd23f",radius=5.0,n=14,size=0.6,gain=.01)],
 frames=[fr('h',0,1.2,10.6,top=6.4,at=.38),fr('d',0,1.4,6.4,top=5.9,at=.36)],shots=[sh('h'),sh('d','w5-0.05',move='push',amount=.2),sh('h','w7-0.05',kick='w7+0.05')],cap_y=.70))
# 3  "Mom quit coffee. Now she's a mug."
b.append(dict(set='kitchen',place=dict(mom=[0,1.8,0],dad=[-5.0,0.2,-16],leo=[4.9,0.4,16]),wear=dict(dad='donut:pink' if 0 else 'donut'),
 do=[D('mom','hold',0,item='mug',until='w3',arm='down'),P('mom',{"rarm.swing":112,"rarm.twist":24,"head.nod":-6},'love','pre'),P('mom',{"rarm.swing":124,"rarm.twist":24,"head.nod":-14},'joy','w2'),
     F('dad','sus'),F('leo','worried'),D('mom','become','w3+0.1',item='mug'),P('mom',PANIC,'shock','w3+0.1'),P('dad','both_arms_up','grin','w3+0.2'),P('leo','hands_on_head','shock','w3+0.15'),
     D('mom','hop','w6'),P('mom',{"arms.raise":[100,50]},'scream','w6')],
 bursts=[dict(at='w3+0.1',pos=[0,2.6,4.0],radius=3.2,n=13,frames=5)],sfx=[['burp','w2+0.1',.5]],
 frames=[fr('g',0,1.6,6.2,top=5.9,at=.36),fr('h',0,1.2,10.8,top=6.4,at=.38)],shots=[sh('g',move='push',amount=.2),sh('h','w3',kick='w3+0.1',az=0)],cap_y=.70))
# 4  "My teacher promised less homework. Now he is homework."
b.append(dict(set='classroom',look=dict(desk_x=[-15,-10,10,15],board="LESS HOMEWORK!|I PROMISE"),place=dict(teach=[0,8.0,180],kai=[-4.6,6.5,160],zoe=[4.6,6.5,200]),
 do=[D('teach','hold','w2',item='homework_up',until='w5',arm='down'),P('teach',{"rarm.swing":150,"larm.raise":26},'grin','w2'),F('kai','joy'),F('zoe','joy'),P('teach',{"rarm.swing":168,"larm.raise":40},'evil','w4'),
     F('kai','shock','w4'),F('zoe','shock','w4'),D('teach','become','w5+0.12',item='paper'),P('teach',{"arms.raise":[48,48],"arms.swing":[8,8]},'shock','w5+0.12'),P('kai','both_arms_up','joy','w6'),P('zoe','both_arms_up','joy','w6+0.1'),
     D('kai','hop','w8'),D('zoe','hop','w8+0.1'),D('kai','hop','w8+0.6'),D('zoe','hop','w8+0.68'),D('teach','tilt','w5+0.12',wob=5),F('teach','scream','w8')],
 props=[dict(prop='paper_storm',name='pages',pos=[0,10.6,1.0],show='w5+0.12',path=[['w5+0.12',0,10.6,0,0.5],['w8',0,10.6,14,2.2],['w8+1.3',0,10.6,26,-2.0]])],
 bursts=[dict(at='w5+0.12',pos=[0,6.9,4.0],radius=3.4,n=13,frames=5)],
 frames=[fr('h',0,7.6,10.6,top=8.2,at=.33),fr('t',0,7.6,10.0,top=6.0,at=.40)],shots=[sh('h',az=180),sh('t','w5',az=180,kick='w5+0.12')],cap_y=.71))
# 5  "By Friday, half the town was snacks."
snk=dict(zoe=[-4.7,3.6,-5],tess=[0,3.9,0],theo=[4.7,3.6,5],milo=[-7.5,-0.4,-8],lily=[-2.4,0.0,-3],mayor=[2.4,0.0,3],ben=[7.5,-0.4,8],lunch=[-4.7,-4.0,-5],jax=[0,-3.8,0],nora=[4.7,-4.0,5],teach=[-1.9,-7.9,0],kai=[3.0,-7.9,0])
swr=dict(zoe='pizza',tess='soda',theo='cookie',milo='donut:choc',lily='donut:blue',mayor='mug',ben='pizza',lunch='donut:gold',jax='cookie',nora='donut',teach='paper',kai='soda')
b.append(dict(set='school_front',place=snk,wear=swr,
 do=[x for i,w in enumerate(snk) for x in (D(w,'launch',0.02+0.06*(i*5%12),by=[0,0,0],peak=1.3+.35*(i%3),dur=.42,pose=[PANIC,{"arms.swing":[165,165],"arms.raise":[-40,-40]},{"arms.raise":[100,30]}][i%3],face=['joy','scream','shock','grin','dizzy'][i%5],quiet=True),
      D(w,'launch','w%d+%.2f'%(3+i%3,0.07*(i%4)),by=[0,0,0],peak=1.0+.3*(i%2),dur=.4,pose={"arms.raise":[30+20*(i%4),90-15*(i%4)]},face=['joy','scream','shock','grin','dizzy'][i%5],quiet=True),
      D(w,'launch','w6+%.2f'%(0.25+0.05*(i%5)),by=[0,0,0],peak=.9,dur=.36,pose={"arms.swing":[150,150],"arms.raise":[-20,-20]},face=['joy','scream','shock','grin','dizzy'][i%5],quiet=True),D(w,'tilt',0,wob=5))],
 frames=[fr('h',0,-0.6,15.5,top=7.0,at=.34),fr('c',0,2.6,12.6,top=6.0,at=.40)],shots=[sh('h',height='high',move='push',amount=.15),sh('c','w5',az=0,punch='w6')],cap_y=.71))
# 6  "So I picked my promise very carefully."
b.append(dict(set='bedroom',place=dict(leo=[0,0.6,0]),
 do=[P('leo','think','sus','pre'),D('leo','look','w2',turn=26),D('leo','look','w4',turn=-26),D('leo','look','w6-0.05',turn=0),D('leo','launch','w6',by=[0,0,0],peak=.8,dur=.32,pose={"rarm.swing":176,"rarm.raise":4,"larm.raise":28,"larm.twist":24,"head.nod":-6},face='evil',quiet=True)],
 signs=[dict(text='NO PIZZA?',over='leo',z=7.3,show=0.05,hide='w3',size=.82,sfx='tick'),dict(text='NO NAPS?',over='leo',z=7.3,show='w3',hide='w5',size=.82,sfx='tick'),dict(text='AHA!',over='leo',z=7.3,show='w6',size=1.05)],
 frames=[fr('h',0,0.6,7.4,top=5.9,at=.40)],shots=[sh('h',az=-10),sh('h','w3',az=12),sh('h','w6-0.05',az=0,punch='w6')],cap_y=.70))
# 7  "I promised to never be a dinosaur."
b.append(dict(set='driveway',place=dict(leo=[0,3.4,0],dad=[4.6,1.6,14],mom=[-4.5,1.6,-14]),wear=dict(dad='donut',mom='mug'),
 do=[P('leo',OATH,'happy','pre'),F('dad','sus'),F('mom','sus'),P('dad','shrug','worried','w3'),P('mom','shrug','worried','w3+0.1'),D('dad','look','w4',turn=20),D('mom','look','w4',turn=-20),F('leo','smug','w5'),D('leo','nod','w6')],
 signs=[dict(text='NO DINOSAURS',over='leo',z=7.1,show='w1',size=.70)],
 frames=[fr('h',0,2.6,11.2,top=6.2,at=.42),fr('l',0,3.4,8.4,top=6.0,at=.41)],shots=[sh('h'),sh('l','w5',move='push',amount=.18)],cap_y=.72))
# 8  "Then I broke it."
b.append(dict(set='driveway',place=dict(leo=[0,1.0,0],dad=[7.6,5.2,26],mom=[-7.6,5.2,-26]),wear=dict(dad='donut',mom='mug'),
 turkeys=[dict(id='dino',style='dino:roar',scale=2.5,at=[0,-1.5,0],show='w3+0.46',scale_keys=[['w3+0.46',.35],['w3+0.66',1.12],['w3+0.8',1.0]])],
 do=[P('leo',CLAWS,'evil','pre'),D('leo','launch','w1',by=[0,0,0],peak=.9,dur=.3,pose=CLAWS,face='evil',quiet=True),D('leo','launch','w3',by=[0,0,0],peak=.7,dur=.28,pose={"arms.swing":[120,120],"arms.twist":[20,20],"head.nod":-12},face='evil',quiet=True),D('leo','hide','w3+0.46'),F('dad','worried'),F('mom','worried'),D('dad','launch','w3+0.54',by=[2.2,1.2,0],peak=2.0,dur=.5,pose=FLUNG,face='scream'),D('mom','launch','w3+0.54',by=[-2.2,1.2,0],peak=2.0,dur=.5,pose=FLUNG,face='scream')],
 bursts=[dict(at='w3+0.46',pos=[0,3.0,6.0],radius=6.5,n=18,frames=6)],fireworks=[dict(at='w3+0.46',pos=[0,-5,8],color="#7ee26a",radius=9,n=30,size=1.0,gain=1.0)],sfx=[['roar','w3+0.52',1.25]],
 frames=[fr('l',0,1.0,7.0,top=6.0,at=.38),fr('w',0,0,18.5,top=17.4,at=.25)],shots=[sh('l',move='push',amount=.25),sh('w','w3+0.42',kick='w3+0.52')],cap_y=.72))
# 9  "Best promise ever."
b.append(dict(set='driveway',place=dict(mia=[6.6,3.4,16],kai=[-6.6,3.4,-16]),
 turkeys=[dict(id='dino',style='dino:roar',scale=2.5,at=[0,-1.5,0],hover=.5)],
 do=[P('mia','both_arms_up','joy','pre'),P('kai','both_arms_up','joy',0.05),D('mia','hop',0.1),D('kai','hop',0.25),D('mia','hop',0.62),D('kai','hop',0.75)],
 sfx=[['roar','w2+0.12',.4]],frames=[fr('w',0,0,17.5,top=16.4,at=.25)],shots=[sh('w',az=26,height='ground',move='push',amount=.12)],cap_y=.72))
# 10 "I walked to school in one step."
kids=dict(ben=[7.1,2.2,10],zoe=[2.8,3.0,4],nora=[-2.8,3.0,-4],theo=[-7.1,2.2,-10])
b.append(dict(set='school_front',place=kids,
 turkeys=[dict(id='dino',style='dino',scale=3.0,at=[0,-12.5,0],show='w6-0.08',z_ease='in',z_keys=[['w6-0.08',30],['w6+0.28',0]])],
 do=[x for i,w in enumerate(kids) for x in (F(w,'happy'),D(w,'wave','w1+%.2f'%(.1*i)),D(w,'look','w4',nod=-22),F(w,'shock','w4'),D(w,'launch','w6+0.3',by=[0,0,0],peak=3.0+.6*(i%2),dur=.6,pose=FLUNG,face='scream',quiet=bool(i)),P(w,'hands_on_head','scream','w6+0.9'))],
 sfx=[['boom','w6+0.28',1.3],['fall','w4',.3]],bursts=[dict(at='w6+0.28',pos=[0,-5,1.5],radius=9,n=20,frames=6)],
 frames=[fr('w',0,0,19.5,top=20.5,at=.19)],shots=[sh('w',kick='w6+0.28')],cap_y=.565))
# 11 "There was just one problem."
b.append(dict(set='school_front',place=dict(zoe=[5.4,3.6,14],nora=[-5.4,3.6,-14]),
 turkeys=[dict(id='dino',style='dino',scale=3.0,at=[0,-9.0,0],scale_keys=[['w4+0.48',1.0],['w4+0.58',1.06],['w4+0.68',.98],['w4+0.78',1.06],['w4+0.88',.98],['w4+0.98',1.06],['w4+1.08',.99],['w4+1.18',1.04],['w4+1.3',1.0]])],
 do=[F('zoe','worried'),F('nora','worried'),D('zoe','look','w3',nod=-20),D('nora','look','w3',nod=-20),P('zoe','hands_on_head','scream','w4+0.5'),P('nora','hands_on_head','scream','w4+0.5')],
 sfx=[['growl','w4+0.45',1.5]],frames=[fr('w',0,-4,19.0,top=20.0,at=.21)],shots=[sh('w',move='push',amount=.10,kick='w4+0.5')],cap_y=.62))
# 12 "Dinosaurs get hungry."
b.append(dict(set='school_front',place=dict(ben=[3.4,3.6,8],theo=[-3.4,3.6,-8]),
 turkeys=[dict(id='d1',style='dino',scale=3.0,at=[0,-9.0,0],hide='w2'),dict(id='d2',style='dino:roar',scale=3.0,at=[0,-9.0,0],show='w2',pecks=['w2+0.05'])],
 do=[P('ben','arms_crossed','worried','pre'),F('theo','worried'),D('ben','look','w2',nod=-18),D('theo','look','w2',nod=-18),F('ben','terror','w2'),F('theo','terror','w2')],
 sfx=[['roar','w2+0.3',.9]],frames=[fr('head',0,-6,13.5,top=20.2,at=.30)],shots=[sh('head',height='ground',kick='w2+0.05')],cap_y=.72))
# 13 "And my dad is a donut."
b.append(dict(set='school_front',place=dict(dad=[0,3.4,0]),wear=dict(dad='donut'),
 turkeys=[dict(id='d1',style='dino',scale=3.0,at=[0,-10.0,0],hide='w5+0.1'),dict(id='d2',style='dino:roar',scale=3.0,at=[0,-10.0,0],show='w5+0.1',walk=[['w5+0.45',0.0,-6.0]],speed=9,pecks=['w5+0.9','w5+1.4'])],
 do=[F('dad','happy'),D('dad','wave',0.02),D('dad','look','w5+0.1',turn=40),P('dad',PANIC,'scream','w5+0.42'),D('dad','look','w5+0.42',turn=0),D('dad','launch','w5+0.42',by=[0,0,0],peak=1.7,dur=.45,pose=PANIC,face='scream'),D('dad','launch','w5+0.98',by=[0,0,0],peak=1.4,dur=.42,pose={"arms.raise":[100,40]},face='scream'),D('dad','tilt','w5+0.42',wob=7)],
 sfx=[['roar','w5+0.46',1.0],['boing','w5+0.5',.4],['boom','w5+0.9',.8],['roar','w5+1.35',.8]],
 frames=[fr('w',0,0,18.0,top=20.2,at=.21),fr('d',0,2.4,13.4,top=15.6,at=.19)],shots=[sh('w',move='push',amount=.1),sh('d','w5+0.38',kick='w5+0.45')],cap_y=.775))
out('promise',C,b,dict(lines=['MY DAD IS','A DONUT'],until=1.46))
