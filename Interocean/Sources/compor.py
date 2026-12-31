"""Junta os planos com transições e legenda. Uso: compor.py <temp> <legenda.ass> <fontes> <a> <b> <saida.mp4> | --previa <temp> <saida.jpg>"""
import sys, subprocess, numpy as np, cv2
from planos import *
cv2.setNumThreads(1)
W, HH = 1920, 1080; SZ = W*HH*3
DUR = {"zoom": 12, "chicote_e": 12, "chicote_d": 12, "chicote_c": 12, "onda": 22, "luz": 20, "flash": 10, "-": 0}
class Plano:  # leitura sequencial de um plano, em RGB
    def __init__(s, T, i):
        s.i, s.n, s.f = i, -1, None
        s.p = subprocess.Popen(["ffmpeg","-v","error","-threads","1","-i",f"{T}/p{i:02d}.mp4","-vf","scale=in_color_matrix=bt709:in_range=tv","-pix_fmt","rgb24","-f","rawvideo","-"], stdout=subprocess.PIPE, bufsize=SZ)
    def get(s, fr):  # fr = quadro absoluto da linha do tempo
        k = fr-CUTS[s.i]+H
        while s.n < k:
            b = s.p.stdout.read(SZ)
            if len(b) < SZ: break
            s.f = np.frombuffer(b, np.uint8).reshape(HH, W, 3); s.n += 1
        f = s.f
        if SHOTS[s.i][4]:  # aproximação lenta, alternando o sentido
            u = (fr-CUTS[s.i])/(CUTS[s.i+1]-CUTS[s.i]); u = u if s.i % 2 else 1-u
            f = scale(f, 1.02+.05*np.clip(u, -.2, 1.2))
        return f
    def close(s): s.p.stdout.close(); s.p.kill(); s.p.wait()
def scale(f, z, dx=0, dy=0):
    M = np.float32([[z, 0, W/2*(1-z)+dx], [0, z, HH/2*(1-z)+dy]])
    return cv2.warpAffine(f, M, (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
io = lambda p: 4*p**3 if p < .5 else 1-(-2*p+2)**3/2
yy, xx = np.mgrid[0:HH, 0:W].astype(np.float32)
def chicote(A, B, p, d):  # a câmera "varre" de um plano ao outro, com borrão de movimento
    e = io(p); v = min(1, 4*min(p, 1-p)**1.5*1.6)
    if d == "c": C = np.concatenate([A, B], 0); o = int(e*HH); f = C[o:o+HH]; kr = (1, int(1+v*260))
    elif d == "e": C = np.concatenate([A, B], 1); o = int(e*W); f = C[:, o:o+W]; kr = (int(1+v*420), 1)
    else: C = np.concatenate([B, A], 1); o = int((1-e)*W); f = C[:, o:o+W]; kr = (int(1+v*420), 1)
    return cv2.blur(f, kr, borderType=cv2.BORDER_REFLECT_101)
def zoom(A, B, p):  # atravessa o plano, com borrão radial
    e = io(p); s = 0.; m = min(p, 1-p)*2; base = 1+.9*e if p < .5 else .62+.38*e
    f = A if p < .5 else B; S = np.zeros((HH, W, 3), np.float32); n = 13
    for i in range(n): cv2.accumulate(scale(f, base*(1+.22*m*i/n)), S)
    return np.clip(S/n*(1+.18*m), 0, 255).astype(np.uint8)
STOPS = [(0, (255, 122, 20)), (.42, (255, 196, 150)), (.5, (240, 214, 205)), (.62, (140, 205, 235)), (1, (52, 170, 222))]
def onda(A, B, p):  # faixa curva nas cores da logo cruza a tela
    e = p*p*(3-2*p); w = 620*np.sin(np.pi*min(1, max(0, p)))**.6+60
    c = -900+e*(W+1800)
    X = xx-(c+190*np.sin(yy/HH*np.pi*1.5+.4+p*1.6))
    u = (X+w)/w                # 0 = borda de trás, 1 = borda da frente
    af = np.clip(-X/2+.5, 0, 1)[..., None]; at = np.clip((-X-w)/2+.5, 0, 1)[..., None]  # A à frente, B atrás
    uc = np.clip(1-u, 0, 1)
    col = np.stack([np.interp(uc, [s[0] for s in STOPS], [s[1][k] for s in STOPS]) for k in range(3)], -1).astype(np.float32)
    lin = np.exp(-((u-(.52+.13*np.sin(yy/HH*4+1)))*w/7)**2)[..., None]; col += (255-col)*lin*.8   # filete claro, como na logo
    col *= (.9+.1*np.sin(np.clip(u, 0, 1)*np.pi))[..., None]
    sh = 1-.35*np.exp(-np.clip(X, 0, None)/60)[..., None]*(1-af)
    f = A*sh*(1-af)+col*(af-at)+B*at
    return np.clip(f, 0, 255).astype(np.uint8)
def luz(A, B, p):  # dissolve com vazamento de luz quente
    e = io(p); f = A*(1-e)+B.astype(np.float32)*e; m = np.sin(np.pi*p)
    g = np.exp(-(((xx-W*(-.1+1.2*p))/620)**2+((yy-HH*.35)/620)**2))[..., None]*m
    l = g*np.array([255, 150, 60], np.float32)+m*26*np.array([1, .75, .5], np.float32)
    return np.clip(255-(255-f)*(255-np.clip(l, 0, 255))/255, 0, 255).astype(np.uint8)
def flash(A, B, p):
    f = A if p < .4 else B; a = .75*(p/.4 if p < .4 else ((1-p)/.6)**1.5)
    return np.clip(f*(1-a)+np.array([255, 244, 225])*a, 0, 255).astype(np.uint8)
def render(T, frames):
    op = {}
    def g(i, fr):
        if i not in op: op[i] = Plano(T, i)
        return op[i].get(fr)
    for fr in frames:
        i = max(j for j in range(len(SHOTS)) if CUTS[j] <= fr); f = None
        for c in (i, i+1):
            if 0 < c < len(SHOTS):
                t = SHOTS[c][6]; d = DUR[t]; a = CUTS[c]-d//2
                if a <= fr < a+d:
                    p = (fr-a+.5)/d; A, B = g(c-1, fr), g(c, fr)
                    f = {"z": zoom, "o": onda, "l": luz, "f": flash}[t[0]](A, B, p) if t[0] != "c" else chicote(A, B, p, t[-1])
        if f is None: f = g(i, fr)
        for j in [j for j in op if j < i and CUTS[j+1]+H < fr]: op.pop(j).close()
        yield fr, f
    for j in op.values(): j.close()
if __name__ == "__main__":
    if sys.argv[1] == "--previa":
        T, out = sys.argv[2:4]; cs = [int(x) for x in sys.argv[4].split(",")]
        fr = sorted({f for c in cs for f in [CUTS[c]+k*DUR[SHOTS[c][6]]//12 for k in (-5, -3, -1, 0, 2, 4)]}); rows = [cv2.resize(f, (480, 270), interpolation=cv2.INTER_AREA) for _, f in render(T, fr)]
        cv2.imwrite(out, np.vstack([np.hstack(rows[k:k+6]) for k in range(0, len(rows)//6*6, 6)])[..., ::-1]); sys.exit()
    T, ass, fonts, a, b, out = sys.argv[1:7]; a, b = int(a), int(b)
    vf = f"setpts=PTS+{a}/{FPS}/TB,ass={ass}:fontsdir={fonts},setpts=PTS-STARTPTS," + ("fade=in:0:10," if a == 0 else "") + "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
    enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r",str(FPS),"-i","-","-vf",vf,"-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-preset","veryfast","-crf","19","-maxrate","12M","-bufsize","24M","-threads","1",out], stdin=subprocess.PIPE)
    for _, f in render(T, range(a, b)): enc.stdin.write(np.ascontiguousarray(f).tobytes())
    enc.stdin.close(); sys.exit(enc.wait())
