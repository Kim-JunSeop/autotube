from lib import *
C=dict(kai='kai',teach='teacher',leo='red',zoe='zoe',mia='mia',theo='theo',lily='lily',jax='jax',nora='nora',tess='tess',milo='milo',ben='ben',mayor='mayor',gran='grandma',rosa='rosa',remy='remy')
SUN=dict(desk_x=[-14.0,-8.0,8.0,14.0],window='sun')
UP={"arms.swing":[165,165],"arms.raise":[-40,-40]}
b=[]
# 0 "Kai doesn't have a dog. He does now."
b.append(dict(set='classroom',look=SUN,place=dict(kai=[3.0,3.0,10],teach=[-3.4,2.8,-20]),
 turkeys=[dict(id='dog',style='dog:paper',scale=3.9,at=[-0.2,-10.0,0],walk=[[0.0,-0.2,-7.2]],speed=10,z_keys=[[0.0,0.3],[0.14,0.9],[0.3,0]],pecks=[0.5,'w4+0.32','w7'])],
 do=[P('kai',{"arms.swing":[150,150],"arms.raise":[10,10]},'scream'),P('teach',{"rarm.swing":130,"rarm.raise":20,"larm.raise":30},'shock'),J('kai',.02,1.2,.34,{"arms.raise":[88,60]},'scream',by=(.5,.5,0)),J('teach',.02,1.2,.34,{"arms.raise":[60,88]},'scream',by=(-.5,.4,0)),
     P('kai','hands_on_head','scream',.5),P('teach',{"rarm.swing":130,"rarm.raise":20,"larm.raise":30},'shock',.5),D('kai','look','w5',turn=-34),F('kai','worried','w5'),F('kai','shock','w7'),J('kai','w7+0.05',.9,.3,{"arms.raise":[80,80]},'scream',by=(.9,.5,0),start=(.5,.5,0))],
 props=[dict(prop='paper_storm',name='pages',pos=[0,-9.5,1.0],path=[[0,0,-9.5,0,0.0],[0.5,0,-9.5,20,2.0],[2.2,0,-9.5,50,-3.0]])],
 sfx=[['boom',0.3,.8],['bark',0.0,.9],['bark','w7+0.3',1.0]],
 frames=[dict(name='h',pos=[-0.2,0.0,-0.2],size=[11.6,2.0,12.4])],shots=[sh('h',kick=0.3,punch='w7')],cap_y=.735))
# 1 "In this town, every excuse comes true."
b.append(dict(set='classroom',look=dict(desk_x=[-15,-10,10,15],window='sun',board="EVERY EXCUSE|COMES TRUE"),place=dict(teach=[1.4,8.6,180],zoe=[-5.0,5.4,150],leo=[5.2,5.2,206]),
 turkeys=[dict(id='dog',style='dog',scale=2.9,at=[-13.5,8.6,-90],walk=[['w3+0.1',-5.4,8.6]],speed=13,pecks=['w5+0.1','w6+0.1'])],
 do=[P('teach',{"rarm.swing":150,"rarm.twist":-20,"larm.raise":20},'angry'),P('teach',{"rarm.swing":120,"rarm.twist":-20,"larm.raise":20},'angry','w2'),P('teach',{"rarm.swing":155,"rarm.twist":-20,"larm.raise":20},'talk','w3'),F('teach','shock','w5'),
     J('teach','w5+0.2',1.0,.36,{"arms.raise":[88,88]},'scream',by=(1.5,-.2,0)),F('zoe','happy'),F('leo','happy'),P('zoe',{"arms.raise":[80,80]},'shock','w4+0.1'),P('leo','hands_on_head','shock','w5+0.2'),J('teach','w6+0.2',.9,.34,{"arms.raise":[110,60]},'pain',by=(2.4,-.4,0),start=(1.5,-.2,0))],
 sfx=[['bark','w4',.9],['wood_knock','w2',.6],['hit_soft','w5+0.2',.6]],
 frames=[fr('h',0,8.0,11.4,top=9.4,at=.27)],shots=[sh('h',az=180,punch='w5+0.15')],cap_y=.72))
# 2 "He said a dog ate his homework."
run=dict(kai=[18,0.0],mia=[20.6,-2.7],jax=[20.8,2.7],lily=[23.4,-0.9],milo=[23.8,3.6],tess=[24.0,-3.9],nora=[26.0,1.2])
b.append(dict(set='school_hall',place={w:[v[0],v[1],90] for w,v in run.items()},life=[0,0],
 turkeys=[dict(id='dog',style='dog:paper',scale=3.3,at=[37.0,0.0,90],walk=[[0.0,-10,0.0]],speed=17.5,front=True,z_keys=[[round(.2*k,1),1.3*(k%2)] for k in range(10)],pecks=['w4+0.1','w6+0.2'])],
 do=[x for i,w in enumerate(run) for x in (D(w,'run',0,to=[run[w][0]-60,run[w][1]],stop=False),F(w,['scream','terror','shock','scream'][i%4]))],
 props=[dict(prop='homework_up',name='homework',pos=[2.0,1.6,6.0],path=[[0,20,2.6,30,6.4,-60],[.8,10,2.0,200,8.0,-20],[1.77,-3,1.0,420,6.4,-60]]),dict(prop='homework_up',name='h2',pos=[2.0,1.6,6.0],path=[[0,24,-3.4,30,6.0,-40],[.8,13,-2.6,-160,8.4,20],[1.77,0,-3.0,-330,7.0,60]]),
        dict(prop='paper_storm',name='pages',pos=[24,0,1.5],yaw=90,path=[[0,26,0,90,1.0],[1.8,4,0,110,0.4]])],
 sfx=[['bark',0.05,1.0],['bark','w3',1.1],['boom',.4,.4],['boom',.8,.6],['boom',1.2,.4],['whoosh',.7,.7]],
 shots=[shot('kai','wide','chest',0,0,follow=True,move='push',amount=.12)],cap_y=.745))
# 3 "Zoe said she was sick. Now she's green."
cl=dict(zoe=[0,3.0,0],mia=[3.6,1.6,20],theo=[-3.6,1.6,-20],leo=[6.6,-0.6,24],lily=[-6.6,-0.6,-24],jax=[2.2,-2.6,8],nora=[-2.2,-2.6,-8])
COUGH={"rarm.swing":118,"rarm.twist":40,"head.nod":16,"torso.pitch":10}
b.append(dict(set='classroom',look=dict(desk_x=[-15,-10,10,15],window='sun'),place=cl,
 do=[P('zoe',{"larm.raise":10},'sad'),P('zoe',COUGH,'sad','w1'),P('zoe',{**COUGH,"torso.pitch":18,"head.nod":26},'pain','w2'),P('zoe',COUGH,'sad','w3'),P('zoe',{**COUGH,"torso.pitch":18,"head.nod":26},'pain','w4'),P('zoe',{"arms.raise":[20,20]},'worried','w5-0.05'),
     D('zoe','tint','w5+0.05',color='#6cf04a',dur=.35),D('zoe','bug','w5+0.05',to=1,dur=.45),P('zoe',{"arms.raise":[52,52],"arms.swing":[20,20]},'dizzy','w5+0.3'),D('zoe','tilt','w5+0.3',wob=7),F('zoe','shock','w7')]
  +[x for i,w in enumerate(['mia','theo','leo','lily','jax','nora']) for x in (F(w,'sus'),F(w,'shock','w5+0.1'),J(w,'w5+%.2f'%(.22+.04*i),1.8,.42,{"arms.raise":[86,86],"legs.raise":[18,18]},'scream',by=((1.6 if cl[w][0]>0 else -1.6),-.9,0)),P(w,'hands_on_head','terror','w5+%.2f'%(.75+.04*i)))],
 bursts=[dict(at='w5+0.1',pos=[0,3.6,4.2],radius=3.4,n=13,frames=5)],sfx=[['burp','w5+0.05',.8],['hit_soft','w2',.4],['hit_soft','w4',.4],['rise','w5',.5]],
 frames=[fr('z',0,2.8,6.8,top=5.9,at=.37),fr('h',0,1.6,10.8,top=6.2,ground=.735)],shots=[sh('z',move='push',amount=.12),sh('h','w5-0.02',kick='w5+0.1')],cap_y=.70))
# 4 "Ben said aliens took his homework. Then they took Ben."
b.append(dict(set='school_front',place=dict(ben=[0,1.0,0],leo=[4.0,2.4,24],teach=[-4.1,2.4,-24],mia=[7.2,-0.6,24],kai=[-7.2,-0.6,-24]),
 props=[dict(prop='ufo',name='aliens',pos=[0,0.6,11.6],path=[[0,0,0.6,0,24],['w2+0.1',0,0.6,30,11.6],['w6',0,0.6,120,11.9],['w9+0.25',0,0.6,190,11.6],['w9+0.62',9,-6,240,34]]),
        dict(prop='beam',name='beam',pos=[0,0.6,0],scale=0.92,show='w2+0.18',hide='w9+0.3'),
        dict(prop='homework_up',name='homework',pos=[1.4,1.8,3.6],show='w3-0.05',hide='w5+0.35',path=[['w3-0.05',1.3,2.0,0,3.2,-70],['w4',1.1,1.8,120,6.4,-60],['w5+0.35',0,1.0,330,11.2,-60]]),
        dict(prop='homework_up',name='p2',pos=[-1.4,1.8,3.0],show='w3+0.05',hide='w5+0.5',path=[['w3+0.05',-1.5,1.6,0,1.0,-80],['w5+0.5',0,1.0,-300,11.2,-50]]),
        dict(prop='homework_up',name='p3',pos=[-1.4,1.8,3.0],show='w3+0.12',hide='w5+0.62',path=[['w3+0.12',1.9,2.2,0,.6,-80],['w5+0.62',0,1.0,260,11.2,-50]])],
 do=[P('ben','shrug','talk'),D('ben','hold','pre',item='homework_up',until='w3-0.05',arm='down'),P('teach','arms_crossed','sus'),F('leo','sus'),F('mia','sus'),F('kai','sus'),D('ben','look','w2',nod=-20),F('ben','shock','w2'),P('ben',{"arms.raise":[70,70]},'shock','w3'),
     P('teach','hands_on_head','shock','w2+0.15'),P('leo','hands_on_head','shock','w2+0.2'),F('mia','shock','w2+0.2'),F('kai','shock','w2+0.2'),P('ben',{"arms.raise":[40,40]},'worried','w5'),
     J('ben','w6+0.05',0,.85,{"arms.raise":[96,96],"legs.raise":[24,24],"head.nod":-8},'scream',by=(0,0,8.4)),D('ben','tilt','w6+0.1',wob=14,rspin=60),D('ben','hide','w9+0.12'),
     P('leo',{"rarm.swing":172,"larm.raise":40},'scream','w7'),P('teach',{"larm.swing":172,"rarm.raise":40},'scream','w7'),J('mia','w7',1,.34,{"arms.raise":[80,80]},'scream'),J('kai','w7+.1',1,.34,{"arms.raise":[80,80]},'scream')],
 sfx=[['ufo','w1+0.1',.5],['rise','w6+0.1',.4],['ui_pop','w9+0.12',.9],['whoosh','w9+0.3',1.0]],
 frames=[fr('h',0,1.0,12.0,top=14.8,ground=.755),fr('g',0,1.0,10.6,top=14.4,ground=.79)],shots=[sh('h'),sh('g','w6-0.04',az=-16,punch='w9+0.12')],cap_y=.80))
# 5 "So the rest of us just said, dog."
ln=dict(leo=[0,3.8,0],mia=[3.2,2.0,8],theo=[-3.2,2.0,-8],lily=[6.3,3.8,14],jax=[-6.3,3.8,-14],nora=[1.7,-0.4,4],tess=[-1.7,-2.2,-4],milo=[5.2,-0.6,8])
SHR={"arms.raise":[44,44],"arms.twist":[-27,-27],"head.tilt":14,"head.nod":-4}
b.append(dict(set='classroom',look=dict(desk_x=[-15,-10,10,15],window='sun'),place=ln,
 do=[x for i,w in enumerate(ln) for x in (P(w,'hips' if i%2 else 'arms_crossed','sus'),D(w,'look','w2',turn=(18 if i%2 else -18)),D(w,'look','w5',turn=0),P(w,SHR,'talk','w7-0.03'),J(w,'w7+0.02',.5,.24,SHR,'talk'),F(w,'grin','w7+0.35'))],
 sfx=[['ding','w7+0.32',.4]],frames=[fr('h',0,2.6,10.6,top=5.9,ground=.74),fr('l',0,3.0,7.6,top=5.9,at=.37)],shots=[sh('h',move='push',amount=.14),sh('l','w6-0.04',punch='w7')],cap_y=.70))
# 6 "We have nine dogs now."
coats=['#c58a50','#f3efe6','#3b3b44','#e3a857','#8a5a3a','#b9bec9','#f0c98a','#6b4a35','#d9d2c3']
pos=[(0,-7.4,3.7,0),(6.6,-5.4,2.9,-14),(-6.6,-5.4,2.9,14),(4.9,-13.5,4.7,-8),(-4.9,-13.5,4.7,8),(-4.4,8.8,1.35,16),(4.5,9.0,1.4,-16),(-1.6,10.4,1.15,8),(1.7,10.2,1.2,-8)]
b.append(dict(set='school_front',place=dict(leo=[0,3.8,0],mia=[4.0,3.0,10],theo=[-4.0,3.0,-10]),
 turkeys=[dict(id='d%d'%i,style='dog:'+c,scale=s_,at=[x,y,yaw],front=True,show=round(.02+.055*i,3),scale_keys=[[round(.02+.055*i,3),.3],[round(.12+.055*i,3),1.15],[round(.2+.055*i,3),1.0]],
   z_keys=[[round(.2+.055*i+.12*k,3),(0.8 if k%2 else 0)*(1 if k<11 else 0)] for k in range(12)],pecks=[.75+.09*i,1.2+.07*i]) for i,((x,y,s_,yaw),c) in enumerate(zip(pos,coats))],
 do=[P('leo',SHR,'smug'),P('leo','hands_on_head','shock','w2'),F('mia','happy'),F('theo','happy'),P('mia',UP,'scream','w2'),P('theo',UP,'scream','w2+0.05'),J('leo','w4',1.2,.34,{"arms.raise":[88,88]},'scream')],
 sfx=[['bark',.02,.5],['bark',.36,.4],['bark',.68,.45],['bark','w4+0.32',1.0],['bark','w4+0.5',.9],['bark','w4+0.64',.8]],
 frames=[fr('h',0,3.6,12.4,top=11.6,ground=.70)],shots=[sh('h',height='shoulder',kick='w2',move='push',amount=.08)],cap_y=.62))
# 7 "Then the teacher looked at me."
b.append(dict(set='classroom',look=dict(desk_x=[-15,-10,10,15],window='sun'),place=dict(teach=[0,3.4,0]),
 turkeys=[dict(id='a',style='dog:#f3efe6',scale=2.6,at=[4.5,-5.0,-14],pecks=[.1,.6]),dict(id='b',style='dog:#3b3b44',scale=2.6,at=[-4.5,-5.0,14],pecks=[.35,.85])],
 do=[P('teach','hips','angry'),D('teach','turn','pre',yaw=62),D('teach','turn','w3-0.12',yaw=0),F('teach','furious','w3'),P('teach',{"arms.raise":[26,26],"arms.twist":[22,22],"torso.pitch":14,"head.nod":-10},'furious','w4')],
 sfx=[['bark',.12,.3],['boom','w5+0.2',.35]],frames=[fr('t',0,3.4,5.6,top=5.9,at=.34)],shots=[sh('t',punch='w5',punch_amount=.3)],cap_y=.72))
# 8 "I said, mine was so good, the mayor took it."
b.append(dict(set='classroom',look=dict(desk_x=[-15,-10,10,15],window='sun'),place=dict(leo=[0,3.2,0],mayor=[-13.0,5.0,-90],mia=[4.4,0.4,18],kai=[-4.4,0.4,-18]),
 do=[P('leo',{"rarm.swing":150,"rarm.raise":4,"larm.raise":26,"larm.twist":22},'smug'),D('leo','hold','pre',item='homework_up',until='w8+0.02',arm='down'),F('leo','talk','w2'),F('leo','smug','w4'),P('leo',{"rarm.swing":172,"rarm.raise":4,"larm.raise":26,"larm.twist":22},'grin','w5'),F('mia','sus'),F('kai','sus'),
     D('mayor','run','w6-0.12',to=[16.0,5.4],stop=False),F('mayor','evil'),P('mayor',{"larm.swing":120,"rarm.swing":168},'joy','w8'),D('mayor','hold','w8+0.02',item='homework_up',arm='down'),
     P('leo',{"arms.raise":[88,88]},'shock','w8+0.05'),D('leo','tilt','w8+0.05',wob=10,until='w9+0.4'),F('mia','shock','w8'),F('kai','shock','w7'),P('mia','hands_on_head','shock','w8+0.1'),P('kai','hands_on_head','shock','w8+0.1'),P('leo',SHR,'smug','w9+0.35')],
 sfx=[['sparkle','w5',.5],['whoosh','w8-0.05',1.0],['door_open','w5+0.4',.6]],
 frames=[fr('l',0,3.2,6.6,top=6.4,at=.36),fr('h',0,3.2,10.6,top=6.2,ground=.735)],shots=[sh('l',move='push',amount=.12),sh('h','w6-0.06',punch='w8')],cap_y=.70))
# 9 "Then the teacher made an excuse."
rx=dict(leo=[0,3.8,0],mia=[3.1,2.0,8],kai=[-3.1,2.0,-8],zoe=[6.0,3.6,16],theo=[-6.0,3.6,-16],lily=[2.0,-0.8,4],jax=[-2.0,-0.8,-4])
b.append(dict(set='classroom',look=dict(desk_x=[-15,-10,10,15],window='sun',board="NO EXCUSES!"),place={**rx,'teach':[0,8.8,180]},bugs=dict(zoe=1),
 turkeys=[dict(id='a',style='dog:paper',scale=3.0,at=[0,-7.0,0],show='w4-0.02',pecks=['w5+0.25']),dict(id='b',style='dog:#f3efe6',scale=2.0,at=[6.4,-3.4,-14],show='w4-0.02'),dict(id='c',style='dog:#3b3b44',scale=2.0,at=[-6.4,-3.4,14],show='w4-0.02')],
 do=[D('zoe','tint','pre',color='#6cf04a',dur=.01),P('teach',{"rarm.swing":150,"rarm.twist":30,"larm.raise":10},'worried'),D('teach','look','w2',turn=24),D('teach','look','w3',turn=-24),F('teach','sus','w3')]
  +[D('teach','hide','w4-0.02')]+[D(w,'show','w4-0.02') for w in rx]+[x for i,w in enumerate(rx) for x in (F(w,'happy' if i%2 else 'neutral'),P(w,'hands_on_head' if i%2 else {"arms.raise":[70,70]},['terror','scream','shock'][i%3],'w5+%.2f'%(.04+.03*i)),J(w,'w5+%.2f'%(.1+.03*i),1.1,.34,'hands_on_head' if i%2 else {"arms.raise":[84,84]},['terror','scream','shock'][i%3]))],
 sfx=[['bark','w5+0.25',.8],['ui_scratch','w5+0.05',.6]],
 frames=[fr('t',0,8.8,8.2,top=6.0,at=.42),fr('h',0,2.4,11.0,top=8.2,ground=.735)],shots=[sh('t',az=180),sh('h','w4-0.02',kick='w5+0.1')],cap_y=.70))
# 10 "Sorry class, no school tomorrow. Too much snow."
b.append(dict(set='classroom',look=dict(desk_x=[-15,-10,10,15],window='sun',board="NO SCHOOL|TOMORROW"),place=dict(teach=[0,8.4,180],leo=[2.3,3.6,-4],mia=[5.4,2.0,-8],kai=[-2.3,3.6,4],zoe=[-5.4,2.0,8],theo=[3.9,-0.6,0],lily=[-3.9,-0.6,0]),bugs=dict(zoe=1),
 do=[D('zoe','tint','pre',color='#6cf04a',dur=.01),P('teach',SHR,'worried'),P('teach',{"rarm.swing":150,"rarm.twist":-30,"larm.raise":24},'talk','w2'),P('teach',SHR,'grin','w4')]
  +[D('teach','hide','w5-0.04')]+[D(w,'show','w5-0.04') for w in ('leo','mia','kai','zoe','theo','lily')]+[x for i,w in enumerate(['leo','mia','kai','zoe','theo','lily']) for x in (F(w,'neutral'),D(w,'look','w6-0.05',turn=(140 if i%2 else -140)),P(w,{},'sus','w5'),P(w,SHR,'sus','w7+%.2f'%(.1+.03*i)))],
 sfx=[['ui_question','w7',.5]],
 frames=[fr('t',0,8.4,9.6,top=9.2,at=.25),fr('h',0,1.6,10.8,top=11.2,ground=.735)],shots=[sh('t',az=180,punch='w3'),sh('h','w5-0.04',move='push',amount=.14)],cap_y=.72))
# 11 "It wasn't snowing."
yard=dict(leo=[1.9,4.2,0],teach=[-1.9,4.2,0],mia=[4.9,2.4,8],kai=[-4.9,2.4,-8],zoe=[7.4,4.4,14],theo=[-7.4,4.4,-14],lily=[0,1.0,0],jax=[3.2,-0.8,6],ben=[-3.2,-0.8,-6])
ydogs=[dict(id='a',style='dog:paper',scale=3.2,at=[0,-8.0,0],pecks=[.4]),dict(id='b',style='dog:#f3efe6',scale=2.0,at=[6.8,-5.0,-10]),dict(id='c',style='dog:#3b3b44',scale=2.0,at=[-6.8,-5.0,10])]
yf=lambda: [fr('h',0,1.0,12.6,top=11.5,ground=.735)]
b.append(dict(set='school_front',place=yard,bugs=dict(zoe=1),turkeys=[dict(d) for d in ydogs],
 do=[D('zoe','tint','pre',color='#6cf04a',dur=.01)]+[x for i,w in enumerate(yard) for x in (P(w,SHR if i%3 else UP,['joy','happy','grin'][i%3]),P(w,{},'happy',.35+.03*i),D(w,'look','w2+%.2f'%(.42+.03*i),nod=-34),F(w,'worried','w2+%.2f'%(.6+.03*i)))],
 sfx=[['bird',.1,.8],['bird','w2+0.2',.8],['fall','w2+0.55',.7]],frames=yf(),shots=[sh('h')],cap_y=.745))
# 12 "It is now."
UPS=[{"arms.swing":[172,172],"arms.raise":[-8,-8]},{"arms.raise":[96,96]},{"rarm.swing":172},{"arms.swing":[172,172]}]
b.append(dict(set='school_front',place=yard,bugs=dict(zoe=1),turkeys=[dict(d,pecks=[1.0] if d['id']=='a' else []) for d in ydogs],
 props=[dict(prop='snow_pile',name='snow',pos=[0,0,0],path=[[0,0,0,0,32],[.10,0,0,0,18],[.20,0,0,0,-0.3],[.28,0,0,0,0.35],[.36,0,0,0,0]]),dict(prop='snow_ground',name='white',pos=[0,0,0],show=.19),
        dict(prop='snowfall',name='flakes',pos=[0,0,4],path=[[0,0,0,0,6],[2.0,0,0,0,-16]]),
        dict(prop='snowball',name='lump',pos=[-1.9,4.4,24],show=.9,path=[[.9,-1.9,4.4,0,24],[1.2,-1.9,4.4,0,4.7],[1.3,-1.9,4.4,0,2.7],[1.36,-1.9,4.4,0,3.0],[1.42,-1.9,4.4,0,2.8]])],
 do=[D('zoe','tint','pre',color='#6cf04a',dur=.01)]+[x for i,w in enumerate(yard) for x in (P(w,{},'shock'),D(w,'look','pre',nod=-34),D(w,'look',.22,nod=0),P(w,UPS[i%4],['dizzy','grin','shock','cry','worried','scream'][i%6],.40+.05*i),D(w,'tilt',.22,z=-.35,wob=5,**({'until':1.2} if w=='teach' else {})))]
  +[P('teach',{"rarm.swing":168,"rarm.raise":6,"larm.raise":60},'grin',.62),D('teach','tilt',1.2,z=-1.9),F('teach','dizzy',1.2)],
 bursts=[dict(at=.20,pos=[0,8.0,3],radius=10,n=26,frames=7),dict(at=1.24,pos=[-1.9,5.8,4.4],radius=2.6,n=12,frames=5)],sfx=[['boom',.20,1.5],['whoosh',.0,1.2],['fall',.88,.6],['hit_soft',1.24,1.0],['hit_soft',.3,.9]],
 frames=yf(),shots=[sh('h',kick=.20)],cap_y=.80))
out('excuse',C,b,dict(lines=["KAI DOESN'T",'HAVE A DOG'],until=2.05))
