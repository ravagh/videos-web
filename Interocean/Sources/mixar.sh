#!/bin/bash
# Uso: mixar.sh <narracao.mp3> <trilha> <efeitos.wav> <saida.wav>  (trilha e efeitos cedem espaço à fala)
set -e
ffmpeg -v error -y -i "$1" -i "$2" -i "$3" -filter_complex "
[0:a]aresample=48000,highpass=f=70,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=160:makeup=2,loudnorm=I=-15:TP=-2:LRA=9,aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur=78,asplit=3[v][k1][k2];
[1:a]aresample=48000,volume=-6dB,apad=whole_dur=78[m];[m][k1]sidechaincompress=threshold=0.05:ratio=2.5:attack=60:release=700[md];
[2:a]volume=${SFX:-0}dB[s];[s][k2]sidechaincompress=threshold=0.08:ratio=1.8:attack=15:release=250[sd];
[v][md][sd]amix=inputs=3:normalize=0:duration=longest,atrim=0:78,volume=${GANHO:-0}dB,alimiter=limit=0.80:level=0[a]" -map "[a]" -ar 48000 "$4"
