"""qc.py <clip>: length, format, loudness, black / frozen parts, missing frames of a finished video"""
import subprocess as sp,sys,json,re
import numpy as np
for c in sys.argv[1:]:
    f=f'final/{c}.mp4'; r=lambda a: sp.run(a,shell=True,capture_output=True,text=True)
    p=json.loads(r(f'ffprobe -v error -show_entries stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels,color_space,pix_fmt -show_entries format=duration,size -of json {f}').stdout); v=[s for s in p['streams'] if s['codec_type']=='video'][0]; a=[s for s in p['streams'] if s['codec_type']=='audio'][0]
    tm=json.load(open(f'clips/{c}/timings.json')); print(f"{c}: {float(p['format']['duration']):.2f}s (voice plan {tm['duration']:.2f}s) {v['width']}x{v['height']} {v['r_frame_rate']} {v['nb_frames']} frames {v['codec_name']}/{v['pix_fmt']} audio {a['codec_name']} {a['sample_rate']} {a['channels']}ch {int(p['format']['size'])/1e6:.1f} MB")
    l=r(f'ffmpeg -hide_banner -i {f} -af ebur128=peak=true -vf blackdetect=d=0.05:pix_th=0.06,freezedetect=n=0.0006:d=0.4 -f null -').stderr
    print('  loudness',re.findall(r'I:\s+(-?[\d.]+) LUFS',l)[-1],'LUFS, true peak',re.findall(r'Peak:\s+(-?[\d.]+) dBFS',l)[-1],'dB; black:',re.findall(r'black_start:\S+ black_end:\S+',l) or 'none','; frozen:',re.findall(r'freeze_start: \S+|freeze_duration: \S+',l) or 'none')
    raw=sp.run(f'ffmpeg -v error -i {f} -vf scale=54:96 -f rawvideo -pix_fmt gray -',shell=True,capture_output=True).stdout; x=np.frombuffer(raw,np.uint8).reshape(-1,96*54).astype(float); d=np.abs(np.diff(x,axis=0)).mean(1)
    print('  frames read',len(x),'mean brightness min/max',round(x.mean(1).min()),round(x.mean(1).max()),'identical neighbours',int((d<.01).sum()),'cuts at',[round((i+1)/24,2) for i in np.where(d>28)[0]])
