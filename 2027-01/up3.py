"""up3.py: uploads the three WRT videos (2027-01) as private + scheduled. RUN ONLY AFTER THE USER HAS APPROVED THE FINISHED VIDEOS.
usage: up3.py promise=2027-01-02T06:45 stuck=... excuse=...      (Korean time, one video a day)"""
import json,os,re,shutil,subprocess as sp,sys,time
R='repos/Kim-JunSeop/autotube'; W='/home/claude/w2/up'
base=["weird rule town","in this town","weird rules","story shorts","animated story","animated shorts","funny animation","funny shorts","short stories","storytime","plot twist","3d animation","twist ending","comedy shorts","shorts"]
V=dict(
 promise=("wrt-promise",'My Dad Is a DONUT. And I\'m Hungry 🍩 #shorts',
  "In this town, you become the promise you break. Dad quit donuts for nine whole minutes. Mom quit coffee. So I picked a promise nobody could mess up: never be a dinosaur. 🦖\n\nWhat did you promise this year, and what would you turn into? Tell us in the comments. Already broke it? Leave a like. We won't tell. 🤫\n\n#shorts #inthistown #weirdruletown #newyearsresolution #funny",
  ["new year resolution","new years resolution","broken promise","donut","dinosaur","t rex","coffee","homework"]),
 stuck=("wrt-stuck",'They Both Said "Hi" and Got STUCK Together 🧲 #shorts',
  "Say the same word at the same time in this town, and you're glued together. It started with two kids saying hi. By three o'clock, the blob was bigger than the bus. 🚌\n\nWhat would you say that nobody else would? Drop it in the comments. And if you'd ask for more homework to get free, hit like. 👍\n\n#shorts #inthistown #weirdruletown #school #animation",
  ["stuck together","jinx","same time","glue","school story","classroom","birthday song","teacher"]),
 excuse=("wrt-excuse","Kai Doesn't Have a Dog. It Ate His Homework 🐶 #shorts",
  "Every excuse comes true in this town. Kai blamed a dog he doesn't have. Ben blamed aliens. Then the teacher said there was too much snow. ❄️\n\nWhat's the best excuse you've ever used? Put it in the comments, and like this one if your teacher actually believed it. 😅\n\n#shorts #inthistown #weirdruletown #homework #funny",
  ["dog ate my homework","excuses","homework","aliens","ufo","snow day","giant dog","school story"]))
def sh(c): return sp.run(c,shell=True,capture_output=True,text=True).stdout.strip()
def meta(k):
    b,ti,de,tg=V[k]; return [dict(file='short.mp4',thumb=None,title=ti,description=de,tags=tg+base,category='24',channel='kids',made_for_kids=False,privacy='private',language='en')]
if __name__=='__main__':
    if len(sys.argv)<2:
        for k in V:
            m=meta(k)[0]; t=','.join(m['tags']); print(k,'| title',len(m['title']),'| tags',len(t)+2*sum(' ' in x for x in m['tags']),'| hashtags',m['description'].count('#'),'\n ',m['title']); assert len(m['title'])<=100 and 'localizations' not in m
        sys.exit()
    out={}
    for a in sys.argv[1:]:
        k,at=a.split('='); at=at.replace('T',' '); assert re.fullmatch(r'\d{4}-\d\d-\d\d \d\d:\d\d',at),at      # an empty time would publish at once
        b=V[k][0]; d=f'{W}/{b}'; os.makedirs(d,exist_ok=True); shutil.copy(f'/home/claude/w2/final/{k}.mp4',d+'/short.mp4'); json.dump(meta(k),open(d+'/meta.json','w'),ensure_ascii=False,indent=1)
        r=sp.run(f"cd {d} && rm -rf .git && git init -q -b upload/{b} && git config user.name Claude && git config user.email noreply@anthropic.com && git add -A && git commit -qm '{b}' && git push -qf https://github.com/Kim-JunSeop/autotube upload/{b}",shell=True,capture_output=True,text=True); assert r.returncode==0,r.stderr
        t=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(time.time()-3)); r=sp.run(['gh','api','-X','POST',f'{R}/actions/workflows/upload-files.yml/dispatches','-f','ref=main','-f',f'inputs[branch]=upload/{b}','-f',f'inputs[publish]={at}'],capture_output=True,text=True); assert r.returncode==0,r.stderr
        while 1:
            time.sleep(8); x=json.loads(sh(f"gh api '{R}/actions/workflows/upload-files.yml/runs?per_page=1'"))['workflow_runs'][0]
            if x['created_at']>=t and x['status']=='completed': break
        j=json.loads(sh(f"gh api {R}/actions/runs/{x['id']}/jobs"))['jobs'][0]['id']; l=sh(f"gh api {R}/actions/jobs/{j}/logs"); m=re.search(r'(OK|FAIL) short.mp4[^\n]*',l); print(k,x['id'],x['conclusion'],m and m[0],flush=True)
        if not m or m[1]!='OK': break
        out[k]=dict(id=re.search(r'youtu.be/([\w-]+)',m[0])[1],run=x['id'],at=at); json.dump(out,open(W+'/up.json','w'))
