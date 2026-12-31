"""Trilha original sintetizada (sem licença de terceiros). Uso: trilha.py <saida.wav>"""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR, D = 48000, 78.0; n = int(SR*D); rng = np.random.default_rng(7)
dry = np.zeros((n, 2)); wet = np.zeros((n, 2))
hz = lambda m: 440*2**((m-69)/12)
def add(buf, s, t, g=1., pan=0.):
    i = int(t*SR); s = s[:max(0, n-i)]
    buf[i:i+len(s), 0] += s*g*np.cos((pan+1)*np.pi/4); buf[i:i+len(s), 1] += s*g*np.sin((pan+1)*np.pi/4)
def pad(m, dur, bright):
    t = np.arange(int((dur+1.6)*SR))/SR; s = 0
    for det in (-.06, .05):
        for h in range(1, 7): s = s + np.sin(2*np.pi*hz(m+det)*h*t + rng.uniform(0, 6.3))*np.exp(-h/bright)
    return s*np.clip(t/1.3, 0, 1)*np.clip((dur+1.6-t)/1.6, 0, 1)
def piano(m, v):
    t = np.arange(int(3*SR))/SR; s = 0
    for h in range(1, 8): s = s + np.sin(2*np.pi*hz(m)*h*np.sqrt(1+.0004*h*h)*t)*np.exp(-t*(1.1+.7*h))*np.exp(-(h-1)/(.8+v))
    return s*np.clip(t/.006, 0, 1)*v
def boom(v):
    t = np.arange(int(3*SR))/SR; return np.sin(2*np.pi*(42*t+9*(1-np.exp(-t*9))))*np.exp(-t*2)*np.clip(t/.01, 0, 1)*v
# ré maior: D, A/C#, Bm, G
C = {"D": (38, [57, 62, 66]), "A": (37, [57, 61, 64]), "B": (35, [59, 62, 66]), "G": (31, [59, 62, 67]), "A7": (33, [57, 61, 64])}
SEC = [(0, 19.45, "D G B G A7", 0), (19.45, 35.62, "D A B G", 1), (35.62, 51.22, "D A B A7", 2), (51.22, 71.85, "G D G B A7", 3), (71.85, 77, "D", 4)]
for a, b, ch, lvl in SEC:
    ch = ch.split(); bar = (b-a)/len(ch)
    for i, c in enumerate(ch):
        t0 = a+i*bar; bass, tri = C[c]
        for j, m in enumerate(tri): add(wet, pad(m, bar, 1+.25*lvl), max(0, t0-.25), .05+.008*lvl, (-.5, 0, .5)[j])
        add(dry, pad(bass+12 if bass < 34 else bass, bar, .7), max(0, t0-.15), .05+.02*lvl)
        if lvl in (1, 2, 3):
            seq = [tri[0]+12, tri[1]+12, tri[2]+12, tri[1]+12, tri[2]+12, tri[1]+12, tri[0]+24, tri[2]+12]
            for k in range(8): add(wet, piano(seq[k], .5+.12*lvl), t0+k*bar/8, .075, (-.35, .35)[k % 2])
        elif lvl == 0:
            for k, m in ((0, tri[2]+12), (3, tri[1]+12), (5, tri[0]+12)): add(wet, piano(m, .5), t0+k*bar/8+(.3 if t0 == 0 else 0), .085, (k-3)/8)
        if lvl >= 2 and lvl < 4:
            for k in (0, 4): add(dry, boom(.5), t0+k*bar/8, .16)
for t0 in (19.45, 35.62, 51.22): add(wet, boom(.8), t0, .25)
add(wet, boom(1), 71.85, .5)
for m in (50, 57, 62, 66, 69, 74): add(wet, piano(m, .9), 71.9, .1, (m-62)/30)
for t0, L_ in ((19.45, 1.5), (35.62, 1.8), (51.22, 1.5), (71.85, 2.4)):  # respiro que leva à próxima parte
    q = int(L_*SR); e = np.linspace(0, 1, q)**3
    add(wet, sosfilt(butter(2, [500, 5000], "band", fs=SR, output="sos"), rng.normal(0, 1, q))*e, t0-L_, .035)
ir_t = np.arange(int(2.8*SR))/SR
ir = rng.normal(0, 1, (len(ir_t), 2))*np.exp(-ir_t*2.3)[:, None]; ir = sosfilt(butter(2, [180, 5500], "band", fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir**2).sum(0))
rev = np.stack([fftconvolve(wet[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
x = dry+wet*.7+rev*.45
x = sosfilt(butter(2, 7000, "low", fs=SR, output="sos"), x, axis=0); x = sosfilt(butter(2, 32, "high", fs=SR, output="sos"), x, axis=0)
t = np.arange(n)/SR; x *= (np.clip(t/1.0, 0, 1)*np.clip((D-t)/2.5, 0, 1)**1.5)[:, None]
x = np.tanh(x/np.abs(x).max()*1.3); x *= .7/np.abs(x).max()
wavfile.write(sys.argv[1], SR, (x*32767).astype("int16"))
