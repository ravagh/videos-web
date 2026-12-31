"""Monta os planos de b-roll sobre a narração. Uso: montar_video.py <pasta_dos_clipes> <pasta_temp> <saida.mp4> [indices...]"""
import subprocess, sys, os, json, concurrent.futures as cf
CL, T, OUT = sys.argv[1:4]
FPS = 30
END = 78.0
FLAT = "eq=contrast=1.22:saturation=1.3:brightness=0.02,"   # material sem correção de cor
# início (s), clipe Pixabay, entrada no clipe (s), velocidade, zoom lento, correção, dissolve antes?
SHOTS = [
 (0.00, 74888, 2, 1.25, 0, "", 0),        # Todo grande futuro começa
 (2.00, 116105, 1, 1.2, 0, "", 0),        # com a coragem de dar o primeiro passo
 (5.05, 32052, 3, 1.25, 0, "", 1),        # Em 2026, iniciamos uma nova jornada
 (8.95, 268230, 5.5, 1.2, 0, "", 0),      # movida por grandes ideias
 (12.00, 71122, 2, 1.25, 0, "eq=gamma=1.35:contrast=1.08,", 0),  # novos desafios
 (13.40, 23215, 1, 1, 0, "", 0),          # e, acima de tudo
 (14.75, 225948, 2.6, 1, 0, FLAT, 0),     # confiança no potencial
 (17.10, 154950, 1, 1, 0, "crop=1500:844:0:120,scale=1920:1080:flags=lanczos,", 0),         # das pessoas que fazem parte
 (19.45, 264433, 3, 1, 0, "", 1),         # A Interocean nasce com grandes ambições
 (22.55, 23008, 2, 1, 0, "", 0),          # nenhuma grande conquista
 (24.40, 273921, 1, 1.2, 0, FLAT, 0),     # é construída sozinha
 (26.72, 215751, 3, 1.2, 1, "", 0),       # Cada talento
 (28.08, 40053, 2, 1.2, 0, "", 0),        # cada esforço
 (29.50, 269503, 5.5, 1.2, 0, "", 0),     # cada contribuição
 (32.32, 141056, 0.5, 1.3, 0, "", 0),     # transformar nossa visão em realidade
 (35.62, 358403, 6, 1.5, 0, "", 1),       # 2027 será um ano de crescimento
 (38.90, 176930, 25.5, 2, 0, "", 0),      # oportunidades
 (40.05, 42481, 3, 1, 0, "", 0),          # superação
 (41.30, 211204, 5, 1, 0, "", 0),         # grandes realizações
 (43.08, 31367, 6, 1, 0, "eq=gamma=1.15,", 0),  # desafios pela frente
 (45.02, 29021, 10, 2, 0, "", 0),         # oportunidade de construir
 (47.90, 23759, 10, 1, 0, "", 0),         # algo extraordinário
 (49.85, 137265, 5, 1.2, 0, FLAT, 0),     # juntos
 (51.22, 199001, 5, 3, 0, "", 1),         # este novo ano renove nossos sonhos
 (54.10, 46284, 1.4, 1.2, 0, "", 0),      # fortaleça nossa união
 (55.90, 237249, 1, 1.2, 0, "", 0),       # ir cada vez mais longe
 (59.10, 198887, 0.7, 1, 0, "", 1),       # Obrigado por acreditarem
 (61.82, 269500, 0.3, 1.2, 0, "", 0),     # fazerem parte do início
 (64.55, 129181, 22, 2, 0, "", 0),        # O futuro está à nossa frente
 (67.08, 129250, 5, 3, 1, "", 0),         # vamos construí-lo juntos
 (69.62, 134017, 0, 1.5, 0, "", 0),         # Feliz 2027!
 (71.85, None, 0, 1, 0, "", 1),           # encerramento com a logo
]
X = 0.2  # meia duração do dissolve
if __name__ == "__main__":
    segs = []
    for i, s in enumerate(SHOTS):
        nxt = SHOTS[i+1] if i+1 < len(SHOTS) else None
        a = s[0] - (X if s[6] else 0)
        b = (nxt[0] + (X if nxt[6] else 0)) if nxt else END
        segs.append((i, round(a*FPS), round(b*FPS), s))
    def enc(z):
        i, a, b, (st, cid, off, sp, zoom, eq, dis) = z
        n = b - a; o = f"{T}/s{i:02d}.mp4"
        enc_ = ["-frames:v", str(n), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-pix_fmt", "yuv420p", "-threads", "2", o]
        if cid is None:
            src = ["-framerate", str(FPS), "-i", f"{T}/end/%04d.png"]; vf = "format=yuv420p"
        else:
            src = ["-ss", str(off), "-t", str(n/FPS*sp + 1), "-i", f"{CL}/{cid}.mp4"]
            vf = f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},"
            if zoom:
                vf += f"scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,zoompan=z='1+0.05*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps={FPS},"
            else:
                vf += "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,"
            vf += eq + "colorbalance=bs=0.03:rs=-0.015:rh=0.015:bh=-0.01,eq=contrast=1.04:saturation=1.04,vignette=PI/9,setsar=1,format=yuv420p"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *src, "-vf", vf, *enc_], check=True)
        got = int(subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=nb_frames","-of","csv=p=0",o]))
        return f"s{i:02d} {cid} {got}/{n}" + ("" if got == n else "  <-- CURTO")
    only = [int(x) for x in sys.argv[4:]]
    with cf.ThreadPoolExecutor(3) as ex:
        for r in ex.map(enc, [z for z in segs if not only or z[0] in only]): print(r)
    groups = []
    for z in segs:
        if z[3][6] or not groups: groups.append([])
        groups[-1].append(z)
    inp, f = [], []
    for g, zs in enumerate(groups):
        open(f"{T}/g{g}.txt", "w").write("".join(f"file 's{z[0]:02d}.mp4'\n" for z in zs))
        inp += ["-f", "concat", "-safe", "0", "-i", f"{T}/g{g}.txt"]
        f.append(f"[{g}:v]settb=1/{FPS},setpts=N,fps={FPS}[v{g}]")
    last = "v0"
    for g in range(1, len(groups)):
        f.append(f"[{last}][v{g}]xfade=duration={2*X}:offset={groups[g][0][1]/FPS:.4f}[x{g}]"); last = f"x{g}"
    f.append(f"[{last}]fade=in:0:12[out]")
    subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(f),"-map","[out]","-r",str(FPS),"-c:v","libx264","-preset","veryfast","-crf","14","-pix_fmt","yuv420p",OUT],check=True)
    print(subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=nb_frames,duration","-of","csv=p=0",OUT],text=True))
