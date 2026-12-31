import sys
sys.path.insert(0,'/home/claude/w2/eng/bounce/tools')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import grade as G
F='/home/claude/w2/eng/assets/fonts/Fredoka-var.ttf'; K='/usr/share/fonts/opentype/noto/NotoSansCJK-'
def fred(sz):
    f=ImageFont.truetype(F,sz)
    try: f.set_variation_by_axes([700,100])
    except Exception:
        try: f.set_variation_by_name('Bold')
        except Exception: pass
    return f
def kr(sz,w='Bold'): return ImageFont.truetype(K+w+'.ttc',sz,index=1)
def hook(im,l1,l2,y=0.165):
    W,H=im.size; d=ImageDraw.Draw(im); sz=int(W*0.155)
    while max(d.textlength(t,font=fred(sz)) for t in (l1,l2))>W*0.86: sz-=2
    f=fred(sz); lh=int(sz*1.04); st=max(5,int(sz*0.12)); y0=int(H*y)
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ds=ImageDraw.Draw(sh)
    for k,t in enumerate((l1,l2)): ds.text((W/2,y0+k*lh+int(sz*0.09)),t,font=f,fill=(0,0,0,150),anchor='mt',stroke_width=st,stroke_fill=(0,0,0,150))
    im=Image.alpha_composite(im.convert('RGBA'),sh.filter(ImageFilter.GaussianBlur(sz*0.07))); d=ImageDraw.Draw(im)
    for k,(t,c) in enumerate(((l1,'#ffffff'),(l2,'#ffe14d'))): d.text((W/2,y0+k*lh),t,font=f,fill=c,anchor='mt',stroke_width=st,stroke_fill='#101014')
    return im.convert('RGB')
def frame(n,l1,l2):
    a=np.asarray(Image.open(f'/home/claude/w2/fin/{n}.png').convert('RGB'),np.float32)/255
    im=Image.fromarray((G.grade(a,G.PRESETS['vivid'])*255+0.5).astype('uint8')); return hook(im,l1,l2)
T={
 'a':('1편','약속을 어기면, 끊겠다던 그것이 되는 마을',[('a1','MY DAD IS','A DONUT','1안  결과부터','My dad is a donut.','우리 아빠는 도넛이다',1),('a2',"DAD, DON'T EAT",'THAT DONUT','2안  문제부터',"Dad, don't eat that donut!",'아빠, 그 도넛 먹지 마!',0),('a3','ONE BITE','AND POOF','3안  순간부터','One bite, and Dad was a donut.','한 입 먹자 아빠가 도넛이 됐다',0)]),
 'b':('2편','같은 말을 동시에 하면, 딱 붙어 버리는 마을',[('b1','9 KIDS SAID','ONE WORD','1안  결과부터',"Nine kids said one word. Now they're one blob.",'아홉 명이 같은 말을 하더니 한 덩어리가 됐다',0),('b2',"DON'T SAY IT",'TOGETHER','2안  문제부터',"Whatever you do, don't say it together.",'무슨 일이 있어도 동시에 말하지 마',0),('b3','THEY BOTH','SAID "HI"','3안  순간부터',"They both said hi. Now they're stuck.",'둘이 동시에 "안녕" 했다가 붙어 버렸다',1)]),
 'c':('3편','핑계를 대면, 그 핑계가 진짜가 되는 마을',[('c1',"KAI DOESN'T",'HAVE A DOG','1안  결과부터',"Kai doesn't have a dog. He does now.",'카이는 개가 없다. 이제는 있다',1),('c2',"WHERE'S YOUR",'HOMEWORK?','2안  문제부터',"Where's your homework? Careful what you say.",'숙제 어디 있니? 말조심해',0),('c3','ALIENS TOOK','HIS HOMEWORK','3안  순간부터','Ben said aliens took his homework. Then they took Ben.','외계인이 숙제를 가져갔대. 그러더니 벤도 데려갔다',0)]),
}
def wrap(d,t,f,w):
    out,cur=[],''
    for x in t.split(' '):
        if d.textlength((cur+' '+x).strip(),font=f)>w and cur: out.append(cur); cur=x
        else: cur=(cur+' '+x).strip()
    return out+[cur]
def sheet(key,path):
    no,title,pan=T[key]; PW,PH,g,m=720,1280,36,48; W=3*PW+2*g+2*m; top=170; H=top+PH+330
    im=Image.new('RGB',(W,H),'#14161c'); d=ImageDraw.Draw(im)
    d.rounded_rectangle((m,44,m+150,44+88),22,fill='#ffe14d'); d.text((m+75,44+42),no,font=kr(50,'Black'),fill='#14161c',anchor='mm'); d.text((m+182,44+42),title,font=kr(56,'Black'),fill='#ffffff',anchor='lm')
    for i,(n,l1,l2,lab,en,ko,rec) in enumerate(pan):
        x=m+i*(PW+g); p=frame(n,l1,l2); mask=Image.new('L',p.size,0); ImageDraw.Draw(mask).rounded_rectangle((0,0,PW-1,PH-1),36,fill=255); im.paste(p,(x,top),mask)
        if rec: d.rounded_rectangle((x-5,top-5,x+PW+4,top+PH+4),40,outline='#ffe14d',width=9)
        y=top+PH+30; d.text((x+6,y),lab,font=kr(46,'Black'),fill='#ffe14d' if rec else '#ffffff')
        if rec:
            lx=x+6+d.textlength(lab,font=kr(46,'Black'))+24; d.rounded_rectangle((lx,y+10,lx+104,y+62),16,fill='#ffe14d'); d.text((lx+52,y+35),'추천',font=kr(32,'Black'),fill='#14161c',anchor='mm')
        y+=78
        for t in wrap(d,'“'+en+'”',fred(38),PW-12): d.text((x+6,y),t,font=fred(38),fill='#dfe5f2'); y+=46
        for t in wrap(d,ko,kr(34,'Medium'),PW-12): d.text((x+6,y+2),t,font=kr(34,'Medium'),fill='#9aa5bd'); y+=44
    im.save(path,quality=92); print(path,im.size)
if __name__=='__main__':
    for k in sys.argv[1] : sheet(k,f'/mnt/user-data/outputs/{sys.argv[2]}_{"abc".index(k)+1}.jpg')
