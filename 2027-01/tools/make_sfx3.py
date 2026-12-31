"""Synthesised effects made for this channel (no samples, no licences): bark_0..2, roar_0, ufo_0. numpy + scipy."""
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfiltfilt
SR=48000; O='/home/claude/w2/eng/assets/sfx/'
def curve(t,pts): return np.interp(t,[p[0] for p in pts],[p[1] for p in pts])
def res(x,fc,q):
    """time-varying resonator (one formant): fc array in Hz"""
    y=np.zeros_like(x); lo=bp=0.0
    f=2*np.sin(np.pi*np.minimum(fc,SR/7)/SR); d=1.0/q
    for i in range(len(x)):
        lo+=f[i]*bp; hi=x[i]-lo-d*bp; bp+=f[i]*hi; y[i]=bp
    return y
def voice(dur,f0,form,noise,env,rough,seed,drive=2.2,rev=.12,revg=.16,lp=4200):
    r=np.random.RandomState(seed); t=np.arange(int(dur*SR))/SR
    jit=np.interp(t,np.linspace(0,dur,int(dur*90)+2),r.randn(int(dur*90)+2))
    F=curve(t,f0)*(1+.035*jit); ph=2*np.pi*np.cumsum(F)/SR
    s=sum(np.sin(h*ph+.4*r.rand()*h)/h**.75*(h*F<6500) for h in range(1,34)); s/=np.abs(s).max()
    s=s*(1-.35*rough*(np.sin(ph/2)>0))
    x=(1-noise)*s+noise*r.randn(len(t))*.55
    y=sum(g*res(x,curve(t,fp),q) for fp,q,g in form); y/=np.abs(y).max()
    am=1-rough*.5*(1+np.sin(2*np.pi*np.cumsum(30+9*jit)/SR))*.9
    y=sosfiltfilt(butter(3,lp,fs=SR,output='sos'),np.tanh(drive*y*am*curve(t,env))); n=int(rev*SR*3); ir=r.randn(n)*np.exp(-np.arange(n)/(rev*SR*.55)); ir/=np.sqrt((ir**2).sum())
    y=np.pad(y,(0,n)); w=fftconvolve(y,ir)[:len(y)]; y=y+revg*w; k=int(.02*SR); y[-k:]*=np.linspace(1,0,k)
    return y/np.abs(y).max()*.9
for i,(p,sd,L) in enumerate(((1.0,1,1.0),(1.22,2,.86),(.84,3,1.12))):
    d=.27*L
    y=voice(d,[(0,150*p),(.04*L,310*p),(.09*L,285*p),(.17*L,190*p),(d,105*p)],
      [([(0,420*p),(.05*L,820*p),(.14*L,600*p),(d,380*p)],3.2,1.0),([(0,950),(.05*L,1350*p),(d,820)],4.5,.55),([(0,2500),(d,2300)],6,.2)],
      .16,[(0,0),(.007,1),(.09*L,.95),(.17*L,.42),(d,0)],.28,sd)
    sf.write(O+f'bark_{i}.wav',y.astype('float32'),SR,subtype='PCM_16')
d=1.25
y=voice(d,[(0,88),(.16,150),(.5,128),(.85,92),(d,52)],[([(0,380),(.2,900),(.6,720),(d,300)],2.6,1.0),([(0,1000),(.22,1750),(.7,1300),(d,750)],3.6,.6),([(0,2700),(d,2200)],5,.3)],
  .26,[(0,0),(.05,.8),(.18,1),(.7,.85),(1.0,.4),(d,0)],.75,9,drive=2.8,rev=.25,revg=.26,lp=3000)
sub=np.sin(2*np.pi*np.cumsum(np.interp(np.arange(len(y))/SR,[0,.2,1.2],[45,62,38]))/SR)*np.interp(np.arange(len(y))/SR,[0,.1,.8,1.25],[0,.5,.35,0]); y=y+sub; y=y/np.abs(y).max()*.9
sf.write(O+'roar_0.wav',y.astype('float32'),SR,subtype='PCM_16')
t=np.arange(int(2.3*SR))/SR; v=2*np.pi*np.cumsum(560+95*np.sin(2*np.pi*5.2*t))/SR
y=(np.sin(v)+.35*np.sin(2*v)+.35*np.sin(v*1.498))*.55+.5*np.sin(2*np.pi*92*t)*(.6+.4*np.sin(2*np.pi*11*t)); y*=np.interp(t,[0,.25,1.8,2.3],[0,1,.9,0]); y=y/np.abs(y).max()*.75
sf.write(O+'ufo_0.wav',y.astype('float32'),SR,subtype='PCM_16')
for f in ('bark_0','bark_1','bark_2','roar_0','ufo_0'):
    x,_=sf.read(O+f+'.wav'); S=np.abs(np.fft.rfft(x)); fr=np.fft.rfftfreq(len(x),1/SR); pk=fr[np.argmax(S)]
    e=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same')); print(f,'%.2fs'%(len(x)/SR),'peak %.2f'%np.abs(x).max(),'centroid %d Hz'%((S*fr).sum()/S.sum()),'strongest %d Hz'%pk,'loud part %.0f ms'%(1000*(e>e.max()*.3).sum()/SR),'nan',np.isnan(x).any())
