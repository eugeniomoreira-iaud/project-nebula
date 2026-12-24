#!/usr/bin/env bash
# uso: ./monta.sh prepara | cena NN | tudo | junta
set -e; cd "$(dirname "$0")"; ORD="01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 17 18 16"
prepara(){ gcc -O3 -march=native -ffast-math -shared -fPIC splat.c -o libsplat.so -lm; [ -f cloud.npz ] || { python3 almofala.py 1.0; mv almofala.npz cloud.npz; }; mkdir -p mv t2/v; }
cena(){ case "$1" in 17|18) python3 direta4.py r;; *) python3 film4.py "$((10#$1))";; esac; }
junta(){ : > mv/lista.txt; D=""; for k in $ORD; do echo "file 'N$k.mp4'" >> mv/lista.txt; D="$D $(ffprobe -v error -show_entries format=duration -of csv=p=0 mv/N$k.mp4)"; done
 python3 music.py mv/trilha.wav $D
 ffmpeg -y -loglevel error -f concat -i mv/lista.txt -i mv/trilha.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -af loudnorm=I=-20:TP=-2:LRA=9 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart Nebula-completo.mp4; ffprobe -v error -show_entries format=duration,size -of csv Nebula-completo.mp4; }
case "$1" in prepara) prepara;; cena) cena "$2";; tudo) prepara; for k in $ORD; do [ "$k" = 18 ] || cena "$k"; done; junta;; junta) junta;; *) sed -n 2p "$0";; esac
