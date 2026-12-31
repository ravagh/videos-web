"""Legenda inferior central, palavra falada em laranja. Uso: legenda.py <palavras.json> <narracao.mp3> <saida.ass>"""
import json, re, subprocess, sys
LINHAS = """Todo grande futuro começa
com a coragem de dar o primeiro passo.
Em 2026,
iniciamos uma nova jornada.
Uma jornada movida por grandes ideias,
novos desafios e, acima de tudo,
pela confiança no potencial das pessoas
que fazem parte desta história.
A Interocean nasce com grandes ambições,
mas sabemos que nenhuma grande conquista
é construída sozinha.
Cada talento, cada esforço
e cada contribuição serão fundamentais
para transformar nossa visão em realidade.
2027 será um ano de crescimento,
oportunidades, superação
e grandes realizações.
Teremos desafios pela frente,
mas também teremos a oportunidade
de construir algo extraordinário juntos.
Que este novo ano renove nossos sonhos,
fortaleça nossa união
e nos inspire a ir cada vez mais longe.
Obrigado por acreditarem neste projeto
e por fazerem parte do início desta história.
O futuro está à nossa frente
e vamos construí-lo juntos.
Feliz 2027!
Feliz Ano Novo, Equipe Interocean!""".split("\n")
W = []
for w in json.load(open(sys.argv[1]))["words"]:
    t = (w.get("word") or w.get("text")).strip()
    if t.startswith("-") and W: W[-1][2] = w["end"]; W[-1][3] += t
    else: W.append([0, w["start"], w["end"], t])
log = subprocess.run(["ffmpeg","-hide_banner","-i",sys.argv[2],"-af","silencedetect=-35dB:0.35","-f","null","-"],capture_output=True,text=True).stderr
SIL = list(zip([float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)], [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]))
for w in W:  # o Whisper às vezes começa a palavra dentro da pausa: empurra para onde a voz volta
    for a, b in SIL:
        if a-.02 <= w[1] < b: w[1] = b-.03
norm = lambda s: re.sub(r"\W", "", s.lower())
tc = lambda t: f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
OUT = ["""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: sombra,Poppins SemiBold,86,&H38301204,&H0,&H38301204,&H0,0,0,0,0,100,100,0,0,1,13,0,2,120,120,70,1
Style: fala,Poppins SemiBold,86,&H00FFFFFF,&H0,&H00401A06,&H0,0,0,0,0,100,100,0,0,1,4,0,2,120,120,70,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
k = 0; blocos = []
for L in LINHAS:
    ws = L.split(); g = W[k:k+len(ws)]; k += len(ws)
    assert [norm(x) for x in ws] == [norm(x[3]) for x in g], (L, [x[3] for x in g])
    blocos.append((ws, [x[1] for x in g], g[-1][2]))
assert k == len(W), (k, len(W))
Y = 1080-64
for i, (ws, st, end) in enumerate(blocos):
    fim = min(end+.45, blocos[i+1][1][0]-.02) if i+1 < len(blocos) else 77.0
    ini = max(0, st[0]-.06)
    mv = f"\\move(960,{Y+16},960,{Y},0,140)"
    OUT.append(f"Dialogue: 0,{tc(ini)},{tc(fim)},sombra,,0,0,0,,{{{mv}\\blur12\\fad(110,90)}}{' '.join(ws)}")
    for j in range(len(ws)):
        a = ini if j == 0 else st[j]; b = st[j+1] if j+1 < len(ws) else fim
        tag = (f"{mv}\\fad(110,{90 if len(ws) == 1 else 0})" if j == 0 else f"\\pos(960,{Y})" + ("\\fad(0,90)" if j == len(ws)-1 else ""))
        txt = " ".join((f"{{\\c&H40A0FF&}}{w}{{\\c&HFFFFFF&}}" if x == j else w) for x, w in enumerate(ws))
        OUT.append(f"Dialogue: 1,{tc(a)},{tc(b)},fala,,0,0,0,,{{{tag}}}{txt}")
open(sys.argv[3], "w").write("\n".join(OUT)+"\n"); print(len(blocos), "linhas ok")
