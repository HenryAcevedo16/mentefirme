# Seguir haciendo vídeos en otra PC

## Una sola vez
1. Instala [Git](https://git-scm.com/download/win), [Node.js](https://nodejs.org) (22.18 o más nuevo), [Python](https://www.python.org/downloads/) (marca "Add to PATH") y [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Abre Git Bash y ejecuta:
   ```
   git clone https://github.com/HenryAcevedo16/mentefirme
   cd mentefirme
   bash preparar-pc.sh
   ```
3. Guarda tu clave de Fish Audio en Windows: busca "variables de entorno", crea una de usuario llamada `FISH_API_KEY` y pega la clave. Nunca la escribas en un archivo de esta carpeta: el repositorio es público.

## Cada vídeo
1. Abre los avatares y deja esa ventana abierta: `cd ~/mesh-avatar-studio && npm run dev`
2. Copia `video/src/tiempo.json` (Séneca) o `video/src/familia.json` (Marco) con otro nombre, por ejemplo `amistad.json`, y cambia el guion. `|` separa subtítulos de 3 a 5 palabras; cada línea cambia el plano.
3. Desde `video/`: `bash herramientas/escena.sh amistad`. Genera la voz una sola vez, los labios y el avatar transparente, y dice la duración de la voz.
4. Añade la escena en `video/src/Root.tsx` copiando la de `Tiempo` o `Familia`: `segundos` es esa duración.
5. `node node_modules/@remotion/cli/remotion-cli.js render src/index.ts Amistad out/amistad.mp4`

Con Claude Code basta con abrir esta carpeta y decir: "lee CASA.md y haz el siguiente vídeo de Séneca".

## Qué hay
- `avatares/`: esqueletos, dibujos y piezas de Marco y Séneca. `preparar-pc.sh` los copia a `mesh-avatar-studio/projects`, que es donde se usan.
- No están los `.webm` (pesan demasiado) ni los `.mp4`. Para rehacer uno ya hecho: `bash herramientas/escena.sh tiempo` y el render del paso 5.
- Personaje nuevo: rostro y textos para Gemini como en `Seneca/gemini`, `gemini/importar.py` y `avatares/seneca/work/hacer_rig.py` como modelo.

## Entre las dos PC
`git pull` antes de empezar; al acabar, `git add -A`, `git commit -m "..."` y `git push`.
