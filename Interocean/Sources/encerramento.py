"""Encerramento: fundo azul marinho, logo revelada e um brilho que a percorre. Uso: encerramento.py <logo.png> <saida.mp4>"""
import sys, subprocess
import numpy as np
from PIL import Image
from planos import *
N = CUTS[-1]-CUTS[-2]+H   # sobra só antes: o vídeo acaba aqui
W, HH = 1920, 1080
yy, xx = np.mgrid[0:HH, 0:W].astype(np.float32)
r = np.clip(np.hypot((xx-W/2)/1200, (yy-HH/2)/800), 0, 1)[..., None]
bg = np.array([14., 38, 82], np.float32)*(1-r)+np.array([8., 24, 56], np.float32)*r
bg += np.random.default_rng(1).uniform(-.5, .5, (HH, W, 1)).astype(np.float32)
im = Image.open(sys.argv[1]).convert("RGBA"); LW = 1180; k = LW/im.width
L = np.asarray(im.resize((LW, round(im.height*k)), Image.LANCZOS)).astype(np.float32); LH = L.shape[0]
x0, y0 = (W-LW)//2, (HH-LH)//2-30
ease = lambda t: 1-(1-np.clip(t, 0, 1))**3
cx = np.arange(LW); a1, a2 = int(290*k), int(660*k); s0, s1 = 314*k, 638*k
gx, gy = np.meshgrid(cx, np.arange(LH))
def shift(p, d):
    o = np.zeros_like(p)
    if d > 0: o[:, d:] = p[:, :-d]
    elif d < 0: o[:, :d] = p[:, -d:]
    else: o = p.copy()
    return o
enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r",str(FPS),"-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-preset","ultrafast","-crf","8",sys.argv[2]], stdin=subprocess.PIPE)
for n in range(N):
    t = (n-H)/FPS
    p = ease((t-.2)/.9); wave = L.copy(); wave[:, :a1] = 0; wave[:, a2:] = 0
    wave[..., 3] *= np.clip((s0-60+p*(s1-s0+120)-cx)/60, 0, 1)
    q = ease((t-.6)/.8); d = round(float(1-q)*120)
    le = L.copy(); le[:, a1:] = 0; le = shift(le, d); le[:, a1:] = 0; le[..., 3] *= q
    ri = L.copy(); ri[:, :a2] = 0; ri = shift(ri, -d); ri[:, :a2] = 0; ri[..., 3] *= q
    f = bg.copy(); reg = f[y0:y0+LH, x0:x0+LW]
    sh = np.exp(-(((gx-gy*.5)-(-200+(t-2.0)/1.1*(LW+400)))/55)**2)[..., None]*.75  # brilho
    for l in (wave, le, ri):
        a = l[..., 3:]/255; c = l[..., :3]+(255-l[..., :3])*sh; reg[:] = reg*(1-a)+c*a
    f *= np.clip((N-n)/FPS/.7, 0, 1)
    enc.stdin.write(np.clip(f+.5, 0, 255).astype("uint8").tobytes())
enc.stdin.close(); enc.wait()
