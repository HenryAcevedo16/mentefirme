#!/bin/bash
# Hace el video transparente de una escena hablada a partir de src/<nombre>.json. Necesita Mesh Avatar Studio abierto (npm run dev).
# En el json, "personaje" y "voz_id" son opcionales: sin ellos es Marco Aurelio con la voz de voz-config.json.
# Uso, desde video/: bash herramientas/escena.sh <nombre>    Despues: anadirla en src/Root.tsx y renderizar.
set -e
N=$1; E="${ESTUDIO:-$HOME/mesh-avatar-studio}"; E=$(cygpath -m "$E"); T=$(cygpath -m "$(mktemp -d)"); trap 'rm -rf "$T"' EXIT
dato() { python -X utf8 -c "import json,sys;print(json.load(open(sys.argv[1],encoding='utf-8')).get(sys.argv[2],sys.argv[3]),end='')" "src/$N.json" "$1" "$2"; }
export PERSONAJE=$(dato personaje marco-aurelio); VOZ=$(dato voz_id "")
FF="node node_modules/@remotion/cli/remotion-cli.js ffmpeg -hide_banner -loglevel error -y"
if [ ! -f "../voz-$N.mp3" ]; then
  python -X utf8 ../voz.py "../voz-$N.mp3" "$(python -X utf8 -c "import json,sys;print(' '.join(json.load(open(sys.argv[1],encoding='utf-8'))['bloques']).replace('|',' '),end='')" "src/$N.json")" $VOZ
fi
cp "../voz-$N.mp3" public/
$FF -i "../voz-$N.mp3" -ac 1 -ar 44100 -c:a pcm_s16le "$T/voz.wav"
node --no-warnings herramientas/labios.mjs "$E" "$T/voz.wav" "../voz-$N.json" "herramientas/$N.mjs" | head -1
F=$(node --no-warnings --input-type=module -e "console.log((await import('./herramientas/$N.mjs')).FOTOGRAMAS)")
[ "$2" = voz ] && exit
TEX="$E/projects/$PERSONAJE/built"
if [ $PERSONAJE = marco-aurelio ]; then uv run -q --with numpy --with pillow --with scipy python herramientas/limpiar.py "$TEX" "$T/tex"; TEX="$T/tex"; fi
esperar() { for p in "$@"; do wait "$p"; done; }   # con set -e, corta si falla algun tramo
P=(); for k in 0 1 2; do node herramientas/generar-webm.mjs "$E" "$TEX" "$T/f" "$N.mjs" $((F*k/3)) $((F*(k+1)/3)) & P+=($!); done; esperar "${P[@]}"
[ "$(ls "$T/f" | wc -l)" = "$F" ]
# -g 1: con fotogramas clave sueltos la textura palpita
P=(); for k in 0 1 2 3; do i=$((F*k/4)); echo "file 's$k.webm'" >> "$T/lista.txt"
  $FF -framerate 30 -start_number $i -i "$T/f/f%04d.png" -frames:v $((F*(k+1)/4-i)) -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuva420p" -c:v libvpx-vp9 -crf 20 -b:v 0 -row-mt 1 -threads 3 -cpu-used 4 -deadline good -auto-alt-ref 0 -g 1 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv "$T/s$k.webm" & P+=($!)
done; esperar "${P[@]}"
$FF -f concat -safe 0 -i "$T/lista.txt" -c copy -metadata:s:v:0 alpha_mode=1 "public/${PERSONAJE%%-*}-$N.webm"
echo "public/${PERSONAJE%%-*}-$N.webm: $F fotogramas"
