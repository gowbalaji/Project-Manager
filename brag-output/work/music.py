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

# chords (MIDI) per 2s bar: Am9, Fmaj7, Cmaj7, G6
CH = [[57,60,64,67,71],[53,57,60,64,69],[48,55,59,64,67],[55,59,62,64,71]]
ROOT = [45,41,48,43]
music = np.zeros(N); musicR = np.zeros(N); drums = np.zeros(N); fx = np.zeros(N)
for bar in range(10):
    t0 = bar*2.0; c = CH[bar % 4]
    outro = t0 >= 17.5
    for k, m in enumerate(c):
        sig = keys(m, 2.0 if bar < 9 else 2.6, d=1.3)
        g = .16 if t0 < 4 else .11
        put(music, sig, t0 + .012*k, g); put(musicR, sig, t0 + .012*k + .009, g)
    if 4.0 <= t0 < 17.5:  # syncopated re-strike on beat 3.5
        for k, m in enumerate(c[1:4]):
            s = keys(m+12, .5, d=5); put(music, s, t0+1.25, .045); put(musicR, s, t0+1.258, .045)
    if t0 >= 4.0:
        dur = 1.25 if t0 < 17.5 else 2.5
        put(drums, sub(ROOT[bar%4]-12, dur), t0, .42)
        if t0 < 16.0: put(drums, sub(ROOT[bar%4]-12, .7), t0+1.25, .3)
# outro: hold Am9 from 18.0 onward via bar 9 (c = G6) -> replace with tonic for resolution
music[int(17.5*SR):] *= 0; musicR[int(17.5*SR):] *= 0
for k, m in enumerate(CH[0] + [76]):
    sig = keys(m, 2.5, d=1.0); put(music, sig, 17.5+.015*k, .12); put(musicR, sig, 17.5+.015*k+.009, .12)
put(drums, sub(33, 2.5), 17.5, .42)
# drums: four-on-the-floor 4.0–17.5, shaker 8ths from 0.5 (quiet in hook)
b = 8
while b*BEAT < 17.5:
    put(drums, kick(), b*BEAT, .55 if b % 2 == 0 else .42); b += 1
put(drums, kick(1.0), 17.5, .6)
for i in range(1, 70):
    t = i*.25
    if t >= 17.5: break
    put(drums, shaker(), t, (.05 if t < 4 else .09) * (1.0 if i % 2 else .6))
# fx, all on the 16th grid and in key
pent = [69,72,74,76,79,81,84,86,88,91]  # A minor pentatonic
for i in range(10):  # counter ticks 0–1.125s, rising
    put(fx, pluck(pent[i]+12, .18, .4), i*.125, .09)
put(fx, pluck(76, 1.0, .6), 1.25, .13); put(drums, sub(33, 2.7), 1.25, .22)          # line lands
for t in (3.5, 6.5, 11.0, 14.5, 17.0):            # swells into cuts
    put(fx, swell(.5), t, .035)
put(drums, kick(1.2), 4.0, .25)                  # drop accent
for t, m in zip((7.5,8.0,8.5,9.0), (69,72,76,81)):  # ladder rows
    put(fx, pluck(m, .8, .7), t, .13)
put(fx, pluck(88, .9, 1.0), 10.0, .11); put(fx, pluck(81, .9, .8), 10.0, .08)  # 40x tag
put(fx, click(), 13.5, .5); put(fx, pluck(91, .4, .4), 13.5, .07); put(fx, pluck(84, .6, .5), 13.625, .07)  # approve
for i in range(10):  # typing ticks, 16ths, background
    t = 15.5 + i*.125
    put(fx, click(), t, .12);
put(fx, pluck(76, .6, .5), 16.5, .06)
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
