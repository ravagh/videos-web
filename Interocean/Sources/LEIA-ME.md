# Interocean – Feliz 2027

`Interocean-Feliz-2027_v02.mp4` é a versão atual (transições, legenda e efeitos sonoros). A versão sem sufixo é a primeira entrega.

Para refazer, a partir de `Interocean/` (T = pasta temporária; os clipes `<id>.mp4` vêm das páginas em `creditos-pixabay.json`):

1. `python3 Sources/preparar_planos.py <clipes> T`
2. `python3 Sources/encerramento.py Sources/logo.png T/p31.mp4`
3. `python3 Sources/legenda.py Sources/narracao-palavras.json Sources/narracao.mp3 Sources/legenda.ass`
4. `python3 Sources/compor.py T Sources/legenda.ass Sources/fontes 0 2340 T/video.mp4`
5. `python3 Sources/efeitos.py T/efeitos.wav`
6. `SFX=1 GANHO=-1.3 Sources/mixar.sh Sources/narracao.mp3 Sources/trilha.mp3 T/efeitos.wav T/mix.wav`
7. Junte `T/video.mp4` e `T/mix.wav` com o FFmpeg.

Planos, tempos e transições ficam em `planos.py`; o texto da legenda, em `legenda.py`.
