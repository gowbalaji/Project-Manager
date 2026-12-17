# 120 BPM, A minor, 20s. One beat grid from sample 0. Writes music.wav (stereo, 48 kHz).
import numpy as np, wave
SR = 48000; DUR = 20.0; N = int(SR * DUR); BEAT = 0.5
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def put(buf, sig, t, g=1.0):
    i = int(round(t * SR)); j = min(N, i + len(sig))
    if i < N: buf[i:j] += g * sig[: j - i]
def env(n, a=0.005, d=1.5):
    t = np.arange(n) / SR; return np.minimum(t / a, 1) * np.exp(-t * d)
def keys(m, dur, d=1.6):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sin(2*np.pi*f*t) + .28*np.sin(2*np.pi*2*f*t)*np.exp(-t*4) + .08*np.sin(2*np.pi*3*f*t)*np.exp(-t*7)
    s *= 1 + .025*np.sin(2*np.pi*4.5*t)
    e = env(n, .006, d); e[-int(.05*SR):] *= np.linspace(1, 0, int(.05*SR)); return s * e
def pluck(m, dur=.7, bright=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sin(2*np.pi*f*t) + bright*.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*9) + bright*.12*np.sin(2*np.pi*3*f*t)*np.exp(-t*14)
    return s * env(n, .003, 5.5)
def kick(g=1.0):
    n = int(.42*SR); t = np.arange(n)/SR
    f = 46 + 90*np.exp(-t*30); ph = 2*np.pi*np.cumsum(f)/SR
    return g*np.sin(ph)*np.exp(-t*7.5)*np.minimum(t/.002,1)
def lp(x, a):  # one-pole lowpass
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc += a*(x[i]-acc); y[i] = acc
    return y
def shaker():
    n = int(.07*SR); t = np.arange(n)/SR; x = rng.standard_normal(n)
    x = x - lp(x, .25); return x*np.exp(-t*60)*np.minimum(t/.004,1)
def sub(m, dur):
    n = int(dur*SR); t = np.arange(n)/SR
    s = np.sin(2*np.pi*hz(m)*t) + .15*np.sin(2*np.pi*2*hz(m)*t)
    e = np.minimum(t/.01,1)*np.exp(-t*1.2); e[-int(.03*SR):] *= np.linspace(1,0,int(.03*SR)); return s*e
def click():
    n = int(.03*SR); t = np.arange(n)/SR; x = rng.standard_normal(n); x = lp(x, .35)
    return x*np.exp(-t*220)
def swell(dur=.5):
    n = int(dur*SR); t = np.arange(n)/SR; x = lp(rng.standard_normal(n), .06)
    return x*(t/dur)**2.5*np.minimum((dur-t)/.01,1)

# chords (MIDI) per 2s bar, D minor: Dm9, Bbmaj7, Fmaj7, C6
CH = [[50,53,57,60,64],[46,50,53,57,62],[53,57,60,64,69],[48,52,55,57,64]]
ROOT = [38,34,41,36]
music = np.zeros(N); musicR = np.zeros(N); drums = np.zeros(N); fx = np.zeros(N)
for bar in range(10):
    t0 = bar*2.0; c = CH[bar % 4]
    if t0 >= 17.0: break
    for k, m in enumerate(c):
        sig = keys(m, 2.0, d=1.4); g = .12
        put(music, sig, t0 + .01*k, g); put(musicR, sig, t0 + .01*k + .009, g)
    if t0 >= 2.0:
        for k, m in enumerate(c[1:4]):
            s = keys(m+12, .5, d=5); put(music, s, t0+.75, .04); put(musicR, s, t0+.758, .04); put(music, s, t0+1.75, .035); put(musicR, s, t0+1.758, .035)
    if t0 >= 2.0:
        put(drums, sub(ROOT[bar%4]-12, 1.25), t0, .4)
        put(drums, sub(ROOT[bar%4]-12, .5), t0+1.5, .3)
# bar crossing 17.0 is mid-bar (bar 8 = 16-18): cut harmony at 17.0 and resolve on Dm(add9)
music[int(17.0*SR):] *= 0; musicR[int(17.0*SR):] *= 0
drums[int(17.0*SR):] *= 0
for k, m in enumerate([50,57,60,64,65,69]):
    sig = keys(m, 3.0, d=.95); put(music, sig, 17.0+.015*k, .12); put(musicR, sig, 17.0+.015*k+.009, .12)
put(drums, sub(26, 3.0), 17.0, .42); put(drums, kick(1.0), 17.0, .6); put(drums, kick(.8), 17.5, .35)
# hook: a kick on every card cut, then four-on-the-floor from 3.0 to 17.0
for t in (0, .5, 1.0, 1.5): put(drums, kick(), t, .45)
put(drums, kick(1.2), 3.0, .3)
b = 6
while b*BEAT < 17.0:
    put(drums, kick(), b*BEAT, .55 if b % 2 == 0 else .42); b += 1
for i in range(0, 68):
    t = i*.25
    if t >= 17.0: break
    put(drums, shaker(), t, (.06 if t < 3 else .1) * (1.0 if i % 2 else .6))
pent = [62,65,67,69,72,74,77,79,81,84]  # D minor pentatonic
for i, t in enumerate((0, .5, 1.0, 1.5)): put(fx, pluck(pent[i*2]+12, .4, .7), t, .09)
for i in range(4): put(fx, pluck(pent[4+i]+12, .35, .6), 2.0+i*.125, .08)
for t in (2.5, 6.0, 10.0, 13.5, 16.5): put(fx, swell(.5), t, .035)
for i in range(7): put(fx, pluck(pent[i]+12, .14, .3), 3.75+i*.125, .05)   # stat count ticks
put(fx, pluck(74, .8, .6), 6.9, .1)
for t in (8.0, 9.0): put(fx, swell(.25)[::-1].copy(), t, .05); put(fx, pluck(81, .5, .8), t, .08)  # wipes
for t, m in zip((11.0, 11.5, 12.0), (69, 74, 77)): put(fx, pluck(m, .8, .7), t, .12)
for i in range(6): put(fx, pluck(pent[2+i], .5, .8), 14.5+i*.25, .1)
put(fx, pluck(81, 1.2, .7), 17.5, .1)
for i in range(3): put(fx, pluck(pent[5+i], .6, .5), 18.5+i*.125, .07)
# simple reverb on music + fx
ir_n = int(1.3*SR); tt = np.arange(ir_n)/SR
irL = rng.standard_normal(ir_n)*np.exp(-tt*4.2); irR = rng.standard_normal(ir_n)*np.exp(-tt*4.2)
irL /= np.sqrt((irL**2).sum()); irR /= np.sqrt((irR**2).sum())
def conv(x, ir):
    n = len(x)+len(ir); F = 1 << (n-1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, F)*np.fft.rfft(ir, F), F)[:len(x)]
wetsrc = music + musicR*0 + fx
L = music + fx + drums + .22*conv(wetsrc, irL)
R = musicR + fx + drums + .22*conv(musicR + fx, irR)
# gentle master: tail fade, soft clip, normalize to -1 dBFS
fade = int(.35*SR); L[-fade:] *= np.linspace(1,0,fade); R[-fade:] *= np.linspace(1,0,fade)
m = max(np.abs(L).max(), np.abs(R).max()); L, R = np.tanh(1.3*L/m)/np.tanh(1.3), np.tanh(1.3*R/m)/np.tanh(1.3)
pk = max(np.abs(L).max(), np.abs(R).max()); L *= .89/pk; R *= .89/pk
out = (np.stack([L, R], 1)*32767).astype('<i2')
with wave.open('music.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('ok', out.shape[0]/SR)
