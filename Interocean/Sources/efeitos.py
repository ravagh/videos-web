"""Efeitos sonoros originais, sincronizados com planos.py. Uso: efeitos.py <saida.wav>"""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
from planos import *
SR = 48000; n = int(SR*END); rng = np.random.default_rng(11)
dry = np.zeros((n, 2)); wet = np.zeros((n, 2))
T = lambda d: np.arange(int(d*SR))/SR
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x)
    if hi: x = sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x)
    return x
noise = lambda d: rng.normal(0, 1, int(d*SR))
def env(x, a, r): m = len(x)/SR; t = T(m)[:len(x)]; return x*np.clip(t/a, 0, 1)*np.clip((m-t)/r, 0, 1)
def pk(x): return x/np.abs(x).max()
AMB = 1.
def put(x, t, g, pan=0., rv=0.):  # pan: número ou par (de, para)
    i = int(t*SR); g *= AMB
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, n-i)]; p = np.linspace(*pan, len(x)) if isinstance(pan, tuple) else np.full(len(x), pan)
    s = np.stack([x*np.cos((p+1)*np.pi/4), x*np.sin((p+1)*np.pi/4)], 1)*g
    dry[i:i+len(x)] += s; wet[i:i+len(x)] += s*rv
def sweep(d, f0, f1, peak=.5, q=.8):  # ruído com filtro que varre: base dos whooshes
    m = int(d*SR); x = rng.normal(0, 1, m); u = np.linspace(0, 1, m); y = np.zeros(m)
    c = np.geomspace(f0, f1, 14) ; ctr = np.linspace(0, 1, 14)
    for k, f in enumerate(c):
        y += sosfilt(butter(2, [f/(1+q), min(f*(1+q), 20000)], "band", fs=SR, output="sos"), x)*np.exp(-((u-ctr[k])/.07)**2)/np.sqrt(f)
    e = np.where(u < peak, (u/peak)**2.2, ((1-u)/(1-peak))**1.8); return pk(y*e)
def boom(d=2., f=44, dr=2.2): t = T(d); return np.sin(2*np.pi*(f*t+8*(1-np.exp(-t*10))))*np.exp(-t*dr)*np.clip(t/.004, 0, 1)
def modal(fs, d, dr): t = T(d); return pk(sum(np.sin(2*np.pi*f*t+rng.uniform(0, 6))*np.exp(-t*dr*(1+k*.35))/(1+k*.4) for k, f in enumerate(fs)))
def clank(b=210, d=1.4, dr=5): return pk(modal([b, b*1.71, b*2.63, b*3.9, b*5.13, b*7.2], d, dr)+.5*np.pad(env(filt(noise(.06), 700), .001, .05), (0, int(d*SR)-int(.06*SR)))+.8*np.pad(boom(.5, 60, 9), (0, int(d*SR)-int(.5*SR))))
def horn(d, b=87):
    t = T(d); s = sum(np.sin(2*np.pi*b*r*h*t+rng.uniform(0, 6))/h**1.1 for r in (1, 1.26, 1.5) for h in range(1, 9)); return pk(env(filt(s*(1+.03*np.sin(2*np.pi*5*t)), None, 900), .22, .5))
def sea(d, per=4.5, hi=2600):
    t = T(d); ph = rng.uniform(0, 6); sw = .4+.6*(.5+.5*np.sin(2*np.pi*t/per+ph))**2
    return pk(env(filt(noise(d), 90, 500)*.9*(1.2-sw*.4)+filt(noise(d), 500, hi)*sw, .5, .7))
def beep(k, f=1250): 
    o = np.zeros(int(k*.62*SR)); t = T(.27); b = env(np.sin(2*np.pi*f*t)+.3*np.sin(6*np.pi*f*t), .008, .02)
    for i in range(k): j = int(i*.62*SR); o[j:j+len(b)] = b[:len(o)-j]
    return pk(o)
def motor(d, f=58): t = T(d); return pk(env(filt(sum(np.sin(2*np.pi*f*h*t*(1+.01*np.sin(3*t))+h)/h for h in range(1, 12))+.7*filt(noise(d), 200, 900), None, 900), .15, .25))
def keys(d):
    o = np.zeros(int(d*SR)); t = 0.05
    while t < d-.08:
        c = env(filt(noise(.035), rng.uniform(1200, 2200), 7000), .001, .03)*rng.uniform(.4, 1); i = int(t*SR); o[i:i+len(c)] += c; t += rng.choice([.09, .12, .15, .26])
    return pk(o)
def plane(d): t = T(d); u = t/d; return pk((filt(noise(d), 80, 700)+.5*filt(noise(d), 700, 3200)*np.exp(-((u-.45)/.25)**2))*np.exp(-((u-.5)/.27)**2))
def chime(ns, gap, d=2.2):
    o = np.zeros(int((d+gap*len(ns))*SR)); t = T(d)
    for i, m in enumerate(ns): j = int(i*gap*SR); f = 440*2**((m-69)/12); o[j:j+len(t)] += (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6))*np.exp(-t*3)*np.clip(t/.004, 0, 1)
    return pk(o)
def fogo():  # estouro + chiado
    d = 2.; x = np.pad(boom(1., 62, 6), (0, SR))*1.; c = env(filt(noise(.25), 150, 2500), .001, .24); x[:len(c)] += c*.5
    t = T(1.5); k = (rng.random(len(t)) < .0035*np.exp(-t*2.2))*rng.uniform(.3, 1, len(t)); k = np.convolve(k, np.exp(-np.arange(200)/35)*rng.normal(0, 1, 200))[:len(t)]; j = int(.22*SR); x[j:j+len(k)] += filt(k, 1500)[:len(x)-j]*.8; return pk(x)
# --- transições
for i, s in enumerate(SHOTS):
    c, t = s[0], s[6]
    if t.startswith("chicote"):
        pan = {"e": (.8, -.8), "d": (-.8, .8), "c": 0.}[t[-1]]; f = rng.uniform(.85, 1.2)
        put(sweep(.55, 500*f, 4200*f, .55), c-.3, .30, pan, .12)
    elif t == "zoom": put(sweep(.7, 260, 2600, .62), c-.42, .30, 0, .2); put(boom(.9, 50, 5), c, .24)
    elif t == "onda":
        put(sweep(1.2, 220, 3600, .5), c-.85, .34, (-.9, .9), .3); put(sea(1.8, 1.8, 5000)*np.linspace(1, 0, int(1.8*SR))**1.5, c-.5, .09, (-.3, .6), .2); put(boom(2.4, 40, 2), c-.12, .34, 0, .15)
    elif t == "luz": put(sweep(1.3, 500, 2200, .5, .5), c-.65, .13, (-.5, .5), .5); put(chime([81, 86, 90], .07), c-.1, .035, .2, .9)
    elif t == "flash": put(sweep(.6, 400, 6000, .85), c-.5, .3, 0, .2)
AMB = 1.6  # --- ambiente de cada cena
put(sea(5.4), 0, .15); put(horn(1.0), 4.12, .20, .15, .7)                 # mar e apito na pausa
put(sea(3.9, 2.2, 3800), 5.0, .11, .3)                                    # navio cortando a água
put(sea(1.5, 1.3, 1500), 11.95, .17); put(motor(1.4, 45), 13.4, .05)
put(motor(2.2), 17.2, .055, -.3); put(beep(3), 17.35, .035, -.4, .3)       # empilhadeira
put(clank(150), 20.75, .07, .4, .8); put(clank(190), 22.15, .10, -.3, .7); put(clank(130), 23.3, .06, .5, .8)
put(keys(3.5), 24.5, .13, .1, .1)                                         # escritório
put(clank(330, 1.2, 6), 28.45, .11, .1, .4); put(clank(420, .9, 8), 28.95, .06, .2, .4)
put(motor(2.8, 64), 29.55, .10, (-.2, .3), .5)                            # empilhadeira dentro do contêiner
put(motor(3.2, 50), 32.4, .07, -.2); put(clank(95, 2.0, 3.2), 34.98, .24, -.1, .5)  # contêiner pousando
for k, m in enumerate([86, 90, 93, 88, 95, 90, 98]): put(chime([m], .0, .5), 35.95+k*.4, .03, (-.7, .7, -.3, .4)[k % 4], .5)
put(plane(2.3), 38.55, .24, (-.4, .5), .2); put(sea(1.5, 1.3, 5000), 39.95, .24)
put(sea(2.2, 1.9, 3000), 43.0, .20, -.2)
put(motor(2.9, 52), 45.0, .05, .2); put(beep(4, 1050), 45.2, .022, .4, .4); put(clank(170), 46.7, .09, .2, .6)
put(horn(1.1, 73), 50.42, .10, -.5, 1.)
put(sea(3.4, 3.2), 51.1, .09); put(sea(3.4, 4), 55.8, .08); put(horn(1.0, 80), 58.4, .13, -.3, 1.)
put(motor(2.6), 61.9, .05, .2); put(beep(3), 62.2, .024, .3, .3)
put(sea(2.6, 3), 64.5, .10); put(horn(.9, 87), 66.6, .13, .2, .9); put(clank(120, 1.8, 3.5), 69.12, .13, .2, .7)
AMB = 1.1
for t, g, p in ((69.62, .42, -.5), (70.05, .25, .1), (70.4, .34, .6), (70.95, .28, -.2), (71.4, .26, .4), (71.75, .16, -.5), (72.3, .09, .5)): put(fogo(), t, g, p, .45)
put(chime([74, 78, 81, 86], .11, 3.), 72.5, .09, 0, .9); put(chime([93, 98], .08, 2.), 74.1, .035, .3, 1.)   # logo e brilho
it = T(2.2); ir = rng.normal(0, 1, (len(it), 2))*np.exp(-it*2.8)[:, None]
ir = np.stack([filt(ir[:, c], 200, 5000) for c in (0, 1)], 1); ir /= np.sqrt((ir**2).sum(0))
x = dry+np.stack([fftconvolve(wet[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
x *= np.clip((END-np.arange(n)/SR)/1.5, 0, 1)[:, None]
print("pico", round(float(np.abs(x).max()), 2)); x = np.tanh(x*1.1)/1.1
wavfile.write(sys.argv[1], SR, (np.clip(x, -1, 1)*32767).astype("int16"))
