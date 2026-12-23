set -e
cd "$(dirname "$0")/../../.."
python -I projects/seneca/work/hacer_rig.py
npm run -s validate-rig -- projects/seneca/rig.draft.json
uv run --with numpy --with pillow --with opencv-python-headless tools/build-layers.py projects/seneca --rig rig.draft.json
npm run -s render-poses -- projects/seneca
