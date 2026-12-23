set -e
cd "$(dirname "$0")/../../.."
python -I projects/marco-aurelio/work/hacer_rig.py
npm run -s validate-rig -- projects/marco-aurelio/rig.draft.json
uv run --with numpy --with pillow --with opencv-python-headless tools/build-layers.py projects/marco-aurelio --rig rig.draft.json
npm run -s render-poses -- projects/marco-aurelio
