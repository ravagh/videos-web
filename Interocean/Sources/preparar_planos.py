"""Normaliza cada clipe (1080p, 30 qps, cor) com sobra para as transições. Uso: preparar_planos.py <clipes> <temp>"""
import subprocess, sys, concurrent.futures as cf
from planos import *
CL, T = sys.argv[1:3]
def enc(i):
    st, cid, off, sp, push, eq, tr = SHOTS[i]
    n = CUTS[i+1]-CUTS[i]+2*H
    if cid is None: return
    ss = off-(H/FPS*sp if i else 0); assert ss >= 0, i
    o = f"{T}/p{i:02d}.mp4"
    head = f"tpad=start={H}:start_mode=clone," if i == 0 else ""
    vf = (f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale=1920:1080:force_original_aspect_ratio=increase:flags=bicubic,crop=1920:1080,{eq}"
          f"colorbalance=bs=0.03:rs=-0.015:rh=0.015:bh=-0.01,eq=contrast=1.04:saturation=1.04,vignette=PI/9,setsar=1,{head}tpad=stop_mode=clone:stop_duration=1,format=yuv420p")
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{ss:.3f}","-t",str(n/FPS*sp+.5),"-i",f"{CL}/{cid}.mp4","-vf",vf,"-frames:v",str(n),"-an","-c:v","libx264","-preset","ultrafast","-crf","12","-threads","2",o],check=True)
    return i, n, subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=nb_frames","-of","csv=p=0",o],text=True).strip()
so = [int(x) for x in sys.argv[3:]] or range(len(SHOTS))   # opcional: só estes planos
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(enc, so):
        if r and str(r[1]) != r[2]: print("CURTO", r)
print("ok")
