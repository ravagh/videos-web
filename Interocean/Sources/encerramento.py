"""Quadros do encerramento: fundo azul marinho e logo revelada. Uso: encerramento.py <logo.png> <pasta_saida> <n_quadros>"""
import sys, os
import numpy as np
from PIL import Image
logo, out, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(out, exist_ok=True)
W, H, FPS = 1920, 1080, 30
yy, xx = np.mgrid[0:H, 0:W]
r = np.clip(np.hypot((xx-W/2)/1200, (yy-H/2)/800), 0, 1)[..., None]
bg = np.array([14., 38, 82])*(1-r) + np.array([8., 24, 56])*r
rng = np.random.default_rng(1); bg += rng.uniform(-.5, .5, (H, W, 1))  # evita faixas no degradê
L = Image.open(logo).convert("RGBA"); LW = 1180; k = LW/L.width
L = np.asarray(L.resize((LW, round(L.height*k)), Image.LANCZOS)).astype(float); LH = L.shape[0]
x0, y0 = (W-LW)//2, (H-LH)//2
ease = lambda t: 1-(1-np.clip(t, 0, 1))**3
cx = np.arange(LW); a1, a2 = int(290*k), int(660*k)       # limites INTER | onda | OCEAN
sw0, sw1 = 314*k, 638*k
def shift(part, dx):
    o = np.zeros_like(part); 
    if dx > 0: o[:, dx:] = part[:, :-dx]
    elif dx < 0: o[:, :dx] = part[:, -dx:]
    else: o = part.copy()
    return o
for n in range(N):
    t = n/FPS
    p = ease((t-.25)/1.0)
    wave = L.copy(); wave[:, :a1] = 0; wave[:, a2:] = 0
    edge = sw0-60 + p*(sw1-sw0+120)
    wave[..., 3] *= np.clip((edge-cx)/60, 0, 1)
    q = ease((t-.8)/.9); d = round((1-q)*120)
    left = L.copy(); left[:, a1:] = 0; left = shift(left, d); left[:, a1:] = 0; left[..., 3] *= q
    right = L.copy(); right[:, :a2] = 0; right = shift(right, -d); right[:, :a2] = 0; right[..., 3] *= q
    f = bg.copy(); reg = f[y0:y0+LH, x0:x0+LW]
    for l in (wave, left, right):
        a = l[..., 3:]/255; reg[:] = reg*(1-a) + l[..., :3]*a
    out_f = np.clip((N-n)/FPS/.7, 0, 1); f *= out_f
    Image.fromarray(np.clip(f+.5, 0, 255).astype("uint8")).save(f"{out}/{n:04d}.png", compress_level=1)
