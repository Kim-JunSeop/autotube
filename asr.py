"""Listen to the finished videos with a speech recogniser and compare with the script: shows words that sound or music may hide."""
import json,re,sys,difflib,subprocess
import numpy as np
from faster_whisper import WhisperModel
pcm=lambda f: np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
N={'9':'nine','3':'three','1':'one','2':'two','okay':'ok'}
w=lambda s:[N.get(x,x) for x in re.sub(r"[^a-z0-9' ]"," ",s.lower().replace("’","'").replace("-"," ").replace("o'clock","oclock")).split()]
out={}
for size in ('small.en','medium.en'):
    m=WhisperModel(size,device='cpu',compute_type='int8')
    for c in ('promise','stuck','excuse'):
        seg,_=m.transcribe(pcm(f'v/{c}.mp4'),beam_size=5,word_timestamps=True,condition_on_previous_text=False,vad_filter=False); seg=list(seg)
        words=[(x.word.strip(),round(x.start,2),round(x.probability,2)) for s in seg for x in s.words]; ref=w(open(f'{c}.txt').read()); hyp=w(' '.join(x[0] for x in words))
        d=[(o,' '.join(ref[a:b]),' '.join(hyp[e:f])) for o,a,b,e,f in difflib.SequenceMatcher(None,ref,hyp,False).get_opcodes() if o!='equal']
        out[f'{c} {size}']=dict(text=' '.join(s.text.strip() for s in seg),differences=d,weak=[x for x in words if x[2]<.6]); print(c,size,d)
json.dump(out,open('out/asr.json','w'),indent=1,ensure_ascii=False)
