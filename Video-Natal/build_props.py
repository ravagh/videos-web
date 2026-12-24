"""Gera props.json: cortes sincronizados com a fala + legendas por frase."""
import json
caps = json.load(open('transcripts/audio-natal.captions.json', encoding='utf-8'))
words = [{"t": c["text"].strip(), "s": c["startMs"] / 1000, "e": c["endMs"] / 1000} for c in caps]
for a, b in zip(words, words[1:]):
    if a["t"] == "a" and b["t"].startswith("pé"):
        a["t"], b["t"] = "até", b["t"][2:]
words = [w for w in words if w["t"].strip(" ,.")or w["t"] == ""]
merged = []
for w in words:
    if not w["t"]:
        merged[-1]["e"] = w["e"]
    else:
        merged.append(w)
# frases de legenda: quantidade de palavras de cada linha, na ordem da fala
sizes = []
lines = ["Neste Natal, nosso coração", "se enche de alegria e gratidão.", "Celebramos não apenas o fim de um ano,",
 "mas a beleza de estarmos juntos,", "compartilhando sonhos", "e dando início a novos ciclos.",
 "Cada passo que demos até aqui", "só teve sentido porque você", "fez parte dessa caminhada.",
 "Obrigado pela dedicação,", "pela confiança e por transformar", "o nosso dia a dia em algo tão especial.",
 "É uma alegria imensa construir", "um projeto cheio de propósito", "ao lado de pessoas tão incríveis.",
 "Que este Natal ilumine a sua casa", "e traga momentos inesquecíveis", "com quem você ama.",
 "E que o novo ano venha", "repleto de oportunidades,", "conquistas e muitos motivos para sorrir.",
 "O melhor ainda está por vir.", "E vamos celebrar cada vitória juntos.", "Feliz Natal e um próspero ano novo!"]
phrases, i = [], 0
for line in lines:
    n = len(line.split())
    chunk = merged[i:i + n]
    got = " ".join(w["t"] for w in chunk)
    norm = lambda s: ''.join(ch for ch in s.lower() if ch.isalnum())
    assert norm(got) == norm(line), (line, got)
    phrases.append({"words": [{"t": t, "s": w["s"]} for t, w in zip(line.split(), chunk)], "from": chunk[0]["s"], "to": chunk[-1]["e"]})
    i += n
assert i == len(merged)
for a, b in zip(phrases, phrases[1:]):
    a["to"] = min(a["to"] + 0.5, b["from"])
C = "media/clips/"
# (início, arquivo, movimento)
cuts = [(0, C+"v3565.mp4"), (4.55, C+"v191724.mp4"), (7.1, "media/f2260605.jpg"), (9.35, "media/f1845065.jpg"),
 (13.5, C+"v188778.mp4"), (17.0, "media/f4757711.jpg"), (20.05, C+"v388472.mp4"), (24.05, C+"v186532.mp4"),
 (27.4, "media/f8381774.jpg"), (31.35, C+"v100370.mp4"), (34.15, C+"v142555.mp4"), (37.55, "media/f7626229.jpg"),
 (40.5, C+"v134017.mp4"), (43.9, "media/f4734176.jpg"), (47.55, C+"v21534.mp4"), (50.2, "media/f6688901.jpg"),
 (53.25, C+"v100317.mp4")]
END = 1696 / 30
scenes = [{"src": s, "from": t, "to": cuts[k+1][0] if k+1 < len(cuts) else END} for k, (t, s) in enumerate(cuts)]
json.dump({"scenes": scenes, "phrases": phrases}, open('props.json', 'w'), ensure_ascii=False, indent=1)
print(len(phrases), len(scenes))
