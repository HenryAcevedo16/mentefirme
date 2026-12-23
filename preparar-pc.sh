#!/bin/bash
# Prepara otra PC para hacer videos con los avatares. Uso, desde Git Bash en esta carpeta: bash preparar-pc.sh
# Se puede repetir: no sobrescribe un avatar que ya exista en Mesh Avatar Studio.
set -e
cd "$(dirname "$0")"; E="${ESTUDIO:-$HOME/mesh-avatar-studio}"; VERSION=239565b3b81d4d28ef4f25e720e54d01cdd2d946
for x in git node npm python uv; do command -v $x >/dev/null || { echo "Falta $x: instalalo y repite (enlaces en CASA.md)"; exit 1; }; done
if [ ! -d "$E" ]; then git clone -q https://github.com/shinshin86/mesh-avatar-studio "$E"; git -C "$E" checkout -q $VERSION; fi
(cd "$E" && npm ci && node node_modules/playwright/cli.js install chromium && mkdir -p projects)
for a in avatares/*/; do n=$(basename "$a"); [ -d "$E/projects/$n" ] || cp -r "$a" "$E/projects/$n"; done
(cd video && npm ci)
[ -n "$FISH_API_KEY" ] || echo "AVISO: falta la variable FISH_API_KEY; sin ella no se generan voces nuevas (ver CASA.md)"
echo "Listo. Avatares: $(ls avatares | tr '\n' ' ')"
