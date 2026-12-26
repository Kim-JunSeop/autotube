import json,os,shutil,subprocess as sp,time
R='repos/Kim-JunSeop/autotube'; G='/home/claude/wrtgit'
base=["weird rule town","in this town","weird rules","story shorts","animated story","animated shorts","funny animation","funny shorts","short stories","storytime","plot twist","3d animation","twist ending","comedy shorts","shorts"]
V=[("wrt-growl","growl","2026-12-29 06:45","His Stomach Growls and EVERYONE Falls Down 😵 #shorts",
 "That wasn't an earthquake. That was Leo's stomach. In this town, one growl knocks over everyone around you. He skipped breakfast... on picture day. 📸\n\nWhat did you have for breakfast?\n\n#shorts #inthistown #weirdruletown #funny #animation",
 ["stomach growling","hungry","picture day","school photo","breakfast","pizza","earthquake","school story"],
 "배에서 꼬르륵 소리가 나면 모두 넘어지는 마을 😵 #shorts","지진이 아니라 레오의 배에서 난 소리였어요. 이 마을에서는 꼬르륵 소리가 나면 주변 사람이 모두 넘어져요. 그런데 레오가 사진 찍는 날 아침을 굶었어요. 📸\n\n#shorts #inthistown #weirdruletown"),
("wrt-slushy","slushy","2026-12-30 06:45","Never Drink a Slushy Too Fast 🥶 #shorts",
 "In this town, drink a slushy too fast and you freeze solid. The only cure is laughing. The only kid left is Mia, and Mia is not funny. 🧊\n\nWhat joke would you tell?\n\n#shorts #inthistown #weirdruletown #brainfreeze #animation",
 ["slushy","brain freeze","frozen","ice","freeze challenge","try not to laugh","joke","dance"],
 "슬러시를 급하게 마시면 얼어붙는 마을 🥶 #shorts","이 마을에서는 슬러시를 너무 빨리 마시면 꽁꽁 얼어요. 녹이는 방법은 웃는 것뿐. 그런데 남은 아이는 하나도 안 웃긴 미아예요. 🧊\n\n#shorts #inthistown #weirdruletown"),
("wrt-next-year","next_year","2026-12-31 06:45","He Said \"See You Next Year\" and VANISHED 👋 #shorts",
 "In this town, say \"see you next year\" and you're gone until next year. By dinner, Leo was the only one left. Every swing. All the pizza. Then midnight came. 🎉\n\nWho would you miss first?\n\n#shorts #newyear #inthistown #weirdruletown #animation",
 ["see you next year","new year","new years eve","happy new year","midnight","countdown","disappear","home alone"],
 "\"내년에 봐\"라고 하면 진짜 내년까지 사라지는 마을 👋 #shorts","이 마을에서는 \"내년에 봐\"라고 하면 내년까지 사라져요. 저녁이 되자 레오 혼자 남았어요. 그네도 피자도 전부 레오 것. 그리고 자정이 됐어요. 🎉\n\n#shorts #newyear #inthistown #weirdruletown")]
def sh(c,**k): return sp.run(c,shell=True,capture_output=True,text=True,**k).stdout.strip()
def run(wf,args,ref='main'):
    t=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-3))
    r=sp.run(['gh','api','-X','POST',f'{R}/actions/workflows/{wf}/dispatches','-f','ref='+ref]+[x for k,v in args.items() for x in ('-f',f'inputs[{k}]={v}')],capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr+r.stdout)
    while 1:
        time.sleep(8); x=json.loads(sh(f"gh api '{R}/actions/workflows/{wf}/runs?per_page=1'"))['workflow_runs'][0]
        if x['created_at']>=t and x['status']=='completed': break
    j=json.loads(sh(f"gh api {R}/actions/runs/{x['id']}/jobs"))['jobs'][0]['id']
    return x['id'],x['conclusion'],sh(f"gh api {R}/actions/jobs/{j}/logs")
if __name__=='__main__':
    import re
    out={}
    for b,n,at,ti,de,tg,kt,kd in V:
        d=f'/home/claude/wrt/up/{b}'; os.makedirs(d,exist_ok=True); shutil.copy(f'/home/claude/wrt/st/{n}/out.mp4',d+'/short.mp4')
        json.dump([dict(file='short.mp4',thumb=None,title=ti,description=de,tags=tg+base,category='24',channel='kids',made_for_kids=False,privacy='private',language='en')],open(d+'/meta.json','w'),ensure_ascii=False,indent=1)
        sh(f"cd {d} && rm -rf .git && git init -q -b upload/{b} && git config user.name Claude && git config user.email noreply@anthropic.com && git add -A && git commit -qm '{b}' && git push -qf https://github.com/Kim-JunSeop/autotube upload/{b}")
        i,c,l=run('upload-files.yml',dict(branch='upload/'+b,publish=at)); m=re.search(r'(OK|FAIL) short.mp4[^\n]*',l); print(i,c,m and m[0],flush=True)
        if m and m[1]=='OK': out[n]=dict(id=re.search(r'youtu.be/([\w-]+)',m[0])[1],run=i,at=at)
        json.dump(out,open('/home/claude/wrt/up.json','w'))
        if not m or m[1]!='OK': break
