# 150 BPM, E minor, 20s. One 16th grid (0.1s) from sample 0. Writes music.wav (stereo 48 kHz).
import numpy as np, wave
SR=48000; DUR=20.0; N=int(SR*DUR); BEAT=0.4; S16=0.1
rng=np.random.default_rng(11)
def hz(m): return 440*2**((m-69)/12)
def put(buf,sig,t,g=1.0):
    i=int(round(t*SR)); j=min(N,i+len(sig))
    if 0<=i<N: buf[i:j]+=g*sig[:j-i]
def lp(x,a):
    y=np.empty_like(x); acc=0.0
    for i in range(len(x)): acc+=a*(x[i]-acc); y[i]=acc
    return y
def kick(g=1.0):
    n=int(.3*SR); t=np.arange(n)/SR; f=48+120*np.exp(-t*38); ph=2*np.pi*np.cumsum(f)/SR
    return g*np.tanh(1.6*np.sin(ph))*np.exp(-t*9)*np.minimum(t/.0015,1)
NZ=rng.standard_normal(int(.5*SR))
def clap():
    n=int(.18*SR); t=np.arange(n)/SR; x=NZ[:n]-lp(NZ[:n],.12)
    e=np.exp(-t*28)*(1+.6*((t>.008)&(t<.012))+.6*((t>.018)&(t<.022)))
    return x*e*.7
def hat(o=False):
    n=int((.12 if o else .04)*SR); t=np.arange(n)/SR; x=NZ[:n]-lp(NZ[:n],.5)
    return x*np.exp(-t*(25 if o else 110))
def saw(f,t): return 2*((f*t)%1)-1
def bass(m,dur):
    n=int(dur*SR); t=np.arange(n)/SR; s=saw(hz(m),t)+.5*np.sin(2*np.pi*hz(m)*t)
    s=lp(s,.08); e=np.minimum(t/.004,1)*np.exp(-t*6); e[-int(.01*SR):]*=np.linspace(1,0,int(.01*SR)); return s*e
def stab(ms,dur=.3,bright=.25):
    n=int(dur*SR); t=np.arange(n)/SR; s=np.zeros(n)
    for m in ms:
        for d in (-.06,.06): s+=saw(hz(m)*2**(d/12),t)
    s=lp(s,bright); return s*np.minimum(t/.003,1)*np.exp(-t*9)/len(ms)
def pad(ms,dur):
    n=int(dur*SR); t=np.arange(n)/SR; s=np.zeros(n)
    for m in ms:
        for d in (-.08,0,.08): s+=saw(hz(m)*2**(d/12),t)
    s=lp(s,.03); e=np.minimum(t/.05,1); e[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR)); return s*e/len(ms)
def riser(dur):
    n=int(dur*SR); t=np.arange(n)/SR; x=rng.standard_normal(n)
    out=np.zeros(n); acc=0.0; a=.01+.3*(t/dur)**2
    for i in range(n): acc+=a[i]*(x[i]-acc); out[i]=acc
    return out*(t/dur)**2
def impact():
    n=int(1.2*SR); t=np.arange(n)/SR; f=40+60*np.exp(-t*20); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*3.5)+lp(rng.standard_normal(n),.05)*np.exp(-t*8)*.6
L=np.zeros(N); R=np.zeros(N); drums=np.zeros(N); syn=np.zeros(N); fx=np.zeros(N)
# progression per bar (1.6s): Em, C, G, D
CH=[[64,67,71],[60,64,67],[67,71,74],[62,66,69]]; ROOT=[40,36,43,38]
END=17.2
for bar in range(13):
    t0=bar*1.6
    if t0>=END: break
    c=CH[bar%4]
    put(syn,pad([m-12 for m in c]+[c[0]],1.6),t0,.14)
    for s in range(8):  # 8th-note bass
        tt=t0+s*.2
        if tt<END: put(syn,bass(ROOT[bar%4]-12+(12 if s in (3,7) else 0),.19),tt,.28)
# drums
for b in range(int(END/BEAT)):
    t=b*BEAT; put(drums,kick(),t,.48)
    if b%2==1: put(drums,clap(),t,.35)
for i in range(int(END/S16)):
    t=i*S16; put(drums,hat(i%4==2),t,.06 if i%4==2 else (.035 if i%2 else .02))
# stabs on scene cuts, impacts on slams
for t in (0,1.6,3.2,4.4,5.6,8.4,11.2,14.4,15.2):
    c=CH[int(t/1.6)%4]; put(fx,stab([m+12 for m in c]),t,.16)
for t in (3.2,4.4,15.2): put(fx,impact(),t,.22)
for t in (6.4,7.2,8.8,9.2,9.6,11.6,12.0,12.4,12.8,13.2,13.6,14.8):  # beat hits under single-word cuts
    put(fx,stab([76,79,83] if t<11 else [79,83,86],.15,.4),t,.08)
put(fx,riser(1.2),16.0,.12)   # into the outro
# outro: hit at 17.2, chord + kick at 18.4, ring out
put(drums,kick(1.2),17.2,.7); put(fx,impact(),17.2,.25)
put(syn,pad([52,59,64,67,71],1.2),17.2,.12)
put(drums,kick(1.2),18.4,.7); put(fx,stab([64,67,71,76],.5,.3),18.4,.18)
put(syn,pad([40,52,59,64,67,71],1.6),18.4,.14)
for i in range(3): put(fx,stab([76+[0,3,7][i]],.2,.4),18.8+i*.1,.06)
# reverb send (fx + syn)
ir_n=int(1.0*SR); tt=np.arange(ir_n)/SR
irL=rng.standard_normal(ir_n)*np.exp(-tt*5); irR=rng.standard_normal(ir_n)*np.exp(-tt*5)
irL/=np.sqrt((irL**2).sum()); irR/=np.sqrt((irR**2).sum())
def conv(x,ir):
    n=len(x)+len(ir); F=1<<(n-1).bit_length(); return np.fft.irfft(np.fft.rfft(x,F)*np.fft.rfft(ir,F),F)[:len(x)]
# simple sidechain: duck synths under every kick before 17.2
duck=np.ones(N); dl=int(.18*SR); shape=1-.45*np.exp(-np.arange(dl)/SR*22)
for b in range(int(END/BEAT)):
    i=int(b*BEAT*SR); duck[i:i+dl]=np.minimum(duck[i:i+dl],shape[:len(duck[i:i+dl])])
syn*=duck
wet=syn*.6+fx
L=drums+syn+fx+.18*conv(wet,irL); R=drums+syn+fx+.18*conv(wet,irR)
fade=int(.4*SR); L[-fade:]*=np.linspace(1,0,fade); R[-fade:]*=np.linspace(1,0,fade)
m=max(abs(L).max(),abs(R).max()); L=np.tanh(1.6*L/m)/np.tanh(1.6); R=np.tanh(1.6*R/m)/np.tanh(1.6)
pk=max(abs(L).max(),abs(R).max()); L*=.89/pk; R*=.89/pk
out=(np.stack([L,R],1)*32767).astype('<i2')
with wave.open('music.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('ok')
