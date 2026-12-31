#!/bin/bash
# Uso: mixar.sh <narracao.mp3> <trilha.wav> <visual.mp4> <saida.mp4>  (trilha abaixa sozinha durante a fala)
set -e
ffmpeg -v error -y -i "$1" -i "$2" -i "$3" -filter_complex "
[0:a]aresample=48000,highpass=f=70,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=160:makeup=2,loudnorm=I=-15:TP=-2:LRA=9,aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur=78,asplit[v][k];
[1:a]volume=-5dB[m];[m][k]sidechaincompress=threshold=0.05:ratio=2.5:attack=60:release=700[md];
[v][md]amix=inputs=2:normalize=0:duration=longest,atrim=0:78,alimiter=limit=0.84:level=0[a]" \
 -map 2:v -map "[a]" -c:v copy -c:a aac -b:a 320k -ar 48000 "$4"
