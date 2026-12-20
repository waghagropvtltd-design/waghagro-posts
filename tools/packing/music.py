import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve
SR=44100; DUR=12.5
t=np.arange(int(SR*DUR))/SR
def note(f): return 440*2**((f-69)/12)
out=np.zeros_like(t)
# soft pad: Cmaj9 -> Am9 -> Fmaj9 -> Gsus (3.125 s each)
chords=[[48,55,64,71,74],[45,52,60,67,71],[41,48,57,64,67],[43,50,62,67,69]]
seg=DUR/4
for i,ch in enumerate(chords):
    s0,s1=int(i*seg*SR),int(min(DUR,(i+1)*seg+0.6)*SR); tt=t[s0:s1]-i*seg
    env=np.minimum(1,tt/0.9)*np.exp(-np.maximum(0,tt-seg)/0.4)
    for m in ch:
        f=note(m)
        out[s0:s1]+=0.05*env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt+0.4)+0.12*np.sin(2*np.pi*3*f*tt))*(1+0.08*np.sin(2*np.pi*0.3*tt))
# gentle plucked arpeggio (Karplus-Strong), like a soft guitar/kalimba
def pluck(f,dur=1.6):
    n=int(SR*dur); N=int(SR/f); buf=np.random.default_rng(int(f)).uniform(-1,1,N); y=np.zeros(n)
    for k in range(n):
        y[k]=buf[k%N]; buf[k%N]=0.497*(buf[k%N]+buf[(k+1)%N])
    return y*np.exp(-np.arange(n)/SR*2.2)
arp=[[72,76,79,83],[69,72,76,79],[65,69,72,76],[67,71,74,79]]
step=seg/6
for i,ch in enumerate(arp):
    for j in range(6):
        m=ch[[0,1,2,3,2,1][j]]; st=int((i*seg+j*step+0.4)*SR)
        if st>=len(out): continue
        p=pluck(note(m))*0.16; e=min(len(out),st+len(p)); out[st:e]+=p[:e-st]
# room reverb
ir_t=np.arange(int(SR*1.8))/SR; ir=np.random.default_rng(5).normal(0,1,len(ir_t))*np.exp(-ir_t*3.2); ir[0]=1
wet=fftconvolve(out,ir)[:len(out)]; wet/=np.max(np.abs(wet))
mix=0.65*out/np.max(np.abs(out))+0.35*wet
fade=np.minimum(1,t/1.0)*np.minimum(1,(DUR-t)/1.6)
mix=mix*fade; mix=mix/np.max(np.abs(mix))*0.6
st=np.stack([mix,np.roll(mix,int(0.012*SR))*0.96],1)
wavfile.write('music.wav',SR,(st*32767).astype(np.int16)); print('music ok')
