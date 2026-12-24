"""Trilha natalina (domínio público, tocada com FluidR3) + efeitos sintetizados + narração -> mix.wav"""
import json, subprocess, os
import numpy as np, mido
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
DUR = 1696 / 30
N = int(DUR * SR)
SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
os.makedirs('audio', exist_ok=True)

def midi(events, programs, path):
    """events: (segundo, duração, canal, nota, força)"""
    mid = mido.MidiFile(ticks_per_beat=500)
    tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo', tempo=500000))  # 1 tick = 1 ms
    msgs = [(0, mido.Message('program_change', channel=c, program=p)) for c, p in programs.items()]
    msgs += [(0, mido.Message('control_change', channel=c, control=91, value=80)) for c in list(programs) + [9]]
    for t, d, c, n, v in events:
        msgs.append((int(t * 1000), mido.Message('note_on', channel=c, note=n, velocity=v)))
        msgs.append((int((t + d) * 1000), mido.Message('note_off', channel=c, note=n, velocity=0)))
    last = 0
    for t, m in sorted(msgs, key=lambda x: (x[0], x[1].type == 'note_on')):
        tr.append(m.copy(time=t - last)); last = t
    mid.save(path)

def render(mid, wav, gain=0.6):
    subprocess.run(['fluidsynth', '-ni', '-g', str(gain), '-r', str(SR), '-F', wav, SF, mid], check=True, stdout=subprocess.DEVNULL)

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'B': 11}
def m(s): return NOTE[s[:-1]] + 12 * (int(s[-1]) + 1)
def seq(text): return [(m(a.split(':')[0]), float(a.split(':')[1])) for a in text.split()]
CH = {'C': [48, 52, 55], 'F': [53, 57, 60], 'G': [43, 47, 50], 'G7': [43, 47, 53], 'D7': [50, 54, 60], 'E7': [52, 56, 62], 'Am': [45, 52, 57]}
ev = []

# 1) Noite Feliz (Gruber, 1818): 16 compassos, celesta + cordas + harpa
beat = 33.9 / 48
a = 'G4:1.5 A4:.5 G4:1 E4:3 '
mel = seq(a + a + 'D5:2 D5:1 B4:3 C5:2 C5:1 G4:3 ' + 'A4:2 A4:1 C5:1.5 B4:.5 A4:1 G4:1.5 A4:.5 G4:1 E4:3 ' * 2)
t = 0.05
for n, d in mel:
    ev.append((t, d * beat * 1.05, 0, n + 12, 78)); t += d * beat
for bar, ch in enumerate('C C C C G7 G7 C C F F C C F F C C'.split()):
    t0 = 0.05 + bar * 3 * beat
    for n in CH[ch]:
        ev.append((t0, 3 * beat, 1, n + 12, 52))
    for k, n in enumerate([CH[ch][0], CH[ch][1] + 12, CH[ch][2] + 12, CH[ch][0] + 24, CH[ch][2] + 12, CH[ch][1] + 12]):
        ev.append((t0 + k * beat / 2, beat, 2, n, 46))

# 2) We Wish You a Merry Christmas (tradicional): mais festiva, a partir de 34,1 s
q = 60 / 140
p1 = 'C5:1 C5:.5 D5:.5 C5:.5 B4:.5 A4:1 A4:1 A4:1 D5:1 D5:.5 E5:.5 D5:.5 C5:.5 B4:1 G4:1 G4:1 E5:1 E5:.5 F5:.5 E5:.5 D5:.5 C5:1 A4:1 G4:.5 G4:.5 A4:1 D5:1 B4:1 C5:2 G4:1 '
p2 = p1.rsplit('C5:2', 1)[0] + 'C5:3'
T0 = 34.15
ev.append((T0, q, 3, m('G4'), 80)); ev.append((T0, q, 0, m('G5'), 80))
t = T0 + q
for n, d in seq(p1 + p2):
    ev.append((t, d * q, 3, n, 82)); ev.append((t, d * q, 0, n + 12, 68)); t += d * q
end_mel = t
prog = ['C', 'F', 'D7', 'G', 'E7', 'Am', 'F', 'C']
for bar, ch in enumerate(prog * 2):
    t0 = T0 + q + bar * 3 * q
    for n in CH[ch]:
        ev.append((t0, 3 * q, 1, n + 12, 60))
    ev.append((t0, q, 4, CH[ch][0] - 12, 85))
    for k in (1, 2):
        for n in CH[ch]:
            ev.append((t0 + k * q, q * .6, 4, n + 12, 55))
    for k in range(6):
        ev.append((t0 + k * q / 2, .2, 9, 83 if k % 2 == 0 else 54, 60 if k == 0 else 38))
for n in (48, 55, 60, 64, 67, 72):
    ev.append((end_mel - 3 * q, DUR - end_mel + 3 * q, 1, n, 66))
for k, n in enumerate((72, 76, 79, 84, 88, 91, 96)):
    ev.append((end_mel - 3 * q + k * .09, 2.0, 2, n, 62))
midi(ev, {0: 8, 1: 48, 2: 46, 3: 73, 4: 45}, 'audio/musica.mid')
render('audio/musica.mid', 'audio/musica.wav', 0.55)

# ---------- efeitos ----------
rng = np.random.default_rng(7)
fx = np.zeros((N + SR * 4, 2))
def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if sig.ndim == 1:
        sig = np.stack([sig * min(1, 1 - pan), sig * min(1, 1 + pan)], 1)
    fx[i:i + len(sig)] += sig[:len(fx) - i] * gain
def tl(d): return np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None):
    if lo and hi: sos = butter(2, [lo, hi], 'bandpass', fs=SR, output='sos')
    elif lo: sos = butter(2, lo, 'highpass', fs=SR, output='sos')
    else: sos = butter(2, hi, 'lowpass', fs=SR, output='sos')
    return sosfilt(sos, x)
def noise(d): return rng.standard_normal(int(d * SR))
def norm(x, peak=1.0): return x / (np.abs(x).max() + 1e-9) * peak
def whoosh(d=.8):
    t = tl(d); return norm(filt(noise(d), 300, 2600) * np.sin(np.pi * t / d) ** 3)
def bell(f, d=1.6):
    t = tl(d)
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 2.5), (2.76, .45, 4), (5.4, .2, 7)))
    return norm(y * np.minimum(1, t / .003))
def chime(at, notes=(84, 88, 91, 96), gap=.08, gain=.2):
    for k, n in enumerate(notes):
        add(bell(440 * 2 ** ((n - 69) / 12)), at + k * gap, gain, (k % 3 - 1) * .5)
def fire(d, at, gain):
    bed = norm(filt(noise(d), 80, 500), .25)
    for _ in range(int(d * 14)):
        i = rng.integers(0, len(bed) - 800); L = rng.integers(80, 700)
        bed[i:i + L] += filt(rng.standard_normal(L), 1200) * np.exp(-np.arange(L) / (L / 5)) * rng.uniform(.1, .7)
    env = np.minimum(1, np.minimum(tl(d) / .4, (d - tl(d)) / .6)); add(norm(bed) * env[:len(bed)], at, gain)
def fizz(d, at, gain):
    y = filt(noise(d), 3500) * .12
    for _ in range(int(d * 90)):
        i = rng.integers(0, len(y) - 200); y[i:i + 150] += rng.standard_normal(150) * np.exp(-np.arange(150) / 25) * rng.uniform(.2, 1)
    t = tl(d); add(norm(filt(y, 2500)) * np.minimum(1, np.minimum(t / .25, (d - t) / .5))[:len(y)], at, gain)
def step(at, gain, pan):
    d = .22; t = tl(d)
    y = filt(noise(d), 700, 5000) * np.exp(-t * 18) * (1 + .8 * np.sin(2 * np.pi * 38 * t))
    add(norm(y * np.minimum(1, t / .015)), at, gain, pan)
def boom(at, gain, pan):
    d = 1.8; t = tl(d)
    thud = np.sin(2 * np.pi * (70 * t - 12 * t * t)) * np.exp(-t * 5)
    body = norm(filt(noise(d), hi=900)) * np.exp(-t * 4)
    cr = np.zeros_like(t)
    for _ in range(220):
        i = int(rng.uniform(.12, 1.3) * SR); cr[i:i + 120] += rng.standard_normal(120) * np.exp(-np.arange(120) / 20) * np.exp(-i / SR)
    add(norm(thud + .7 * body + .5 * norm(filt(cr, 2000))), at, gain, pan)
def clink(at, gain):
    for dt, f in ((0, 2350), (.015, 3120), (.11, 2680)):
        add(bell(f, 1.2), at + dt, gain)
def pop(at, gain):
    t = tl(.25); add(norm(np.sin(2 * np.pi * (500 * t - 700 * t * t)) * np.exp(-t * 22) + .5 * filt(noise(.25), 800) * np.exp(-t * 60)), at, gain)
    d = 1.3; t = tl(d); add(norm(filt(noise(d), 4000)) * np.exp(-t * 3), at + .06, gain * .3)
def sleigh(at, d, gain):
    hits = [(at + i * .21, .25, 9, 83, 105 if i % 2 == 0 else 70) for i in range(int(d / .21))]
    midi([(t - at, dd, c, n, v) for t, dd, c, n, v in hits], {}, 'audio/guizo.mid'); render('audio/guizo.mid', 'audio/guizo.wav', 1.0)
    x = wavfile.read('audio/guizo.wav')[1].astype(float)
    x = x[:int((d + .8) * SR)]; add(norm(x), at, gain)

fire(4.8, 0, .22)                                   # lareira da abertura
chime(.15)                                          # título
for c in (4.55, 13.5, 27.4, 40.35, 53.1): add(whoosh(), c - .4, .16)
chime(4.6, (79, 84), .28, .14)                      # vila iluminada
chime(7.15, (88, 91), .12, .11)                     # família
fizz(3.6, 9.4, .11)                                 # estrelinhas
for k in range(6): step(13.75 + k * .56, .2, .25 if k % 2 else -.25)   # passos na neve
chime(17.05, (86, 93), .1, .1)
for k, at in enumerate((20.1, 20.32)): add(norm(filt(noise(.3), 2000, 7000) * np.sin(np.pi * tl(.3) / .3) * (1 + np.sin(2 * np.pi * 23 * tl(.3)))), at, .12)  # fita do presente
chime(20.45, (84, 88, 91, 96, 100), .07, .15)       # presente
chime(24.1, (91, 96), .1, .1)
sleigh(27.35, 1.6, .2)                              # amigos reunidos
clink(31.75, .2)                                    # brinde
chime(34.2, (79, 83, 86, 91, 95, 98), .07, .13)     # luzes acendendo
fire(3.2, 37.5, .15)
for at, g, p in ((40.55, .42, -.5), (41.45, .3, .5), (42.35, .36, 0), (43.2, .24, -.3)): boom(at, g, p)
pop(43.95, .3); fizz(3.4, 44.1, .1)
fizz(2.7, 47.55, .12); chime(48.0, (84, 91, 96), .16, .12)
clink(50.55, .24)
sleigh(53.2, 1.9, .26)
chime(53.55, (84, 88, 91, 96, 100, 103), .08, .17)  # Feliz Natal
boom(54.6, .2, .5); boom(55.3, .16, -.5)
fire(3.3, 53.2, .14)
wavfile.write('audio/efeitos.wav', SR, (np.clip(fx[:N], -1, 1) * 32767).astype(np.int16))

# ---------- mix: narração na frente, música abaixa durante a fala ----------
fc = (f"[0:a]highpass=f=70,loudnorm=I=-16:TP=-2:LRA=9,aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{DUR},asplit=2[voz][key];"
      f"[1:a]apad,atrim=0:{DUR},loudnorm=I=-22:TP=-3:LRA=11,aresample=44100[mus];"
      f"[mus][key]sidechaincompress=threshold=0.04:ratio=3:attack=60:release=600[duck];"
      f"[duck]afade=t=in:d=0.6,afade=t=out:st={DUR-1.2}:d=1.2[m2];"
      f"[2:a]apad,atrim=0:{DUR},afade=t=out:st={DUR-.8}:d=0.8[fx];"
      f"[voz][m2][fx]amix=inputs=3:normalize=0,alimiter=limit=0.89:level=false,atrim=0:{DUR}[out]")
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', 'audio-natal.mp3', '-i', 'audio/musica.wav', '-i', 'audio/efeitos.wav',
                '-filter_complex', fc, '-map', '[out]', '-ar', '48000', 'audio/mix.wav'], check=True)
print('mix ok, melodia termina em', round(end_mel, 2))
