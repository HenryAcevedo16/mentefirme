#!/bin/bash
# Monta el reel con los clips de Flow. Uso: bash blender/montar_flow.sh CARPETA_TEMPORAL
# La carpeta debe tener los subtítulos (t0000-t0635.png, 30 fps) y mezcla.wav, que saca reel_agripino.py.
set -euo pipefail
P="$(cd "$(dirname "$0")/.." && pwd -W)"; D="$1"; C="$P/out/flow-agripino"; F=24
[ "$(ls "$D" | grep -cE '^t[0-9]{4}\.png$')" -eq 636 ] || { echo "faltan subtítulos"; exit 1; }
L=$(ffmpeg -hide_banner -i "$D/mezcla.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | tr -d ' \t"')
v(){ echo "$L" | sed -n "s/^$1:\([-0-9.]*\),*/\1/p"; }
# entrada, segundos en el reel, velocidad (P5 acelerado: la piedra crece en "días", "pensando" y "demasiado")
clip(){ echo "[$1]setpts=(PTS-STARTPTS)/$3,scale=1080:1920:flags=lanczos,setsar=1,fps=$F,tpad=stop_mode=clone:stop_duration=1,trim=duration=$2,setpts=PTS-STARTPTS[c$1];"; }
ffmpeg -v error -y -i "$C/P1.mp4" -i "$C/P2.mp4" -i "$C/P3.mp4" -i "$C/P4.mp4" -i "$C/P5.mp4" -framerate 30 -i "$D/t%04d.png" -i "$D/mezcla.wav" -filter_complex \
 "$(clip 0 3.875 1)$(clip 1 6.417 1)$(clip 2 5.5 1)$(clip 3 2.417 1)$(clip 4 3 1.35)[c0][c1][c2][c3][c4]concat=n=5[b];[5]fps=$F[s];[b][s]overlay=format=auto:shortest=1,format=yuv420p[v];[6]loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset),aresample=48000[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 17 -c:a aac -b:a 192k -movflags +faststart "$P/out/reel-agripino-flow.mp4"
echo "LISTO $P/out/reel-agripino-flow.mp4"
