#!/bin/bash
# Render y montaje del reel. Uso: bash blender/render_reel.sh CARPETA_TEMPORAL
# Se puede relanzar: cada tramo sigue desde el primer cuadro que falte.
set -euo pipefail
P="$(cd "$(dirname "$0")/.." && pwd -W)"; D="$1"; mkdir -p "$D"
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; N=636; FIN=$((N-1))
bl(){ "$B" -b --factory-startup -P "$P/blender/reel_agripino.py" -- "$D" "$@"; }
tramo(){ local a=$1; while [ $a -le $2 ] && [ -s "$D/$3$(printf %04d $a).png" ]; do a=$((a+1)); done
  # el último cuadro escrito puede estar a medias: se repite
  [ $a -gt $1 ] && [ $a -le $2 ] && a=$((a-1)); [ $a -gt $2 ] || bl "$a-$2" "solo=$3" > "$D/log_$3$1.txt" 2>&1; }
# un solo proceso: el límite es la GPU y en paralelo va más lento
tramo 0 $FIN v; tramo 0 $FIN t; bl audio > "$D/log_audio.txt" 2>&1
for x in v t; do n=$(ls "$D" | grep -cE "^$x[0-9]{4}\.png$"); [ "$n" -eq $N ] || { echo "faltan cuadros $x: $n de $N"; exit 1; }; done
L=$(ffmpeg -hide_banner -i "$D/mezcla.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | tr -d ' \t"' )
v(){ echo "$L" | sed -n "s/^$1:\([-0-9.]*\),*/\1/p"; }
mkdir -p "$P/out"
ffmpeg -v error -y -framerate 30 -i "$D/v%04d.png" -framerate 30 -i "$D/t%04d.png" -i "$D/mezcla.wav" -filter_complex \
 "[0][1]overlay=format=auto,format=yuv420p[v];[2]loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset),aresample=48000[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 17 -c:a aac -b:a 192k -movflags +faststart -shortest "$P/out/reel-agripino.mp4"
echo "LISTO $P/out/reel-agripino.mp4"
