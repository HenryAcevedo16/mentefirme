# Drawn variant requests

Required output size: **756 x 1344** pixels, RGBA PNG.

For each variant below, supply `../source.png`, the variant's `mask.png`, and its `prompt.md` to an image editor you trust. The expression eyes (`eyes_sad`, `eyes_surprise`) and closed mouths (`mouth_angry`, `mouth_sad`) are optional; generate only the ones you want. Transparent mask pixels may change; opaque mask pixels must stay identical. Generating these files is a separate action: this command uploads nothing. If the image must stay local, use a local editor.

- `eyes_closed/mask.png` + `eyes_closed/prompt.md` → `../variants/eyes_closed.png`
- `eyes_half/mask.png` + `eyes_half/prompt.md` → `../variants/eyes_half.png`
- `eyes_smile/mask.png` + `eyes_smile/prompt.md` → `../variants/eyes_smile.png`
- `eyes_sad/mask.png` + `eyes_sad/prompt.md` → `../variants/eyes_sad.png`
- `eyes_surprise/mask.png` + `eyes_surprise/prompt.md` → `../variants/eyes_surprise.png`
- `mouth_a/mask.png` + `mouth_a/prompt.md` → `../variants/mouth_a.png`
- `mouth_a_half/mask.png` + `mouth_a_half/prompt.md` → `../variants/mouth_a_half.png`
- `mouth_i/mask.png` + `mouth_i/prompt.md` → `../variants/mouth_i.png`
- `mouth_o/mask.png` + `mouth_o/prompt.md` → `../variants/mouth_o.png`
- `mouth_angry/mask.png` + `mouth_angry/prompt.md` → `../variants/mouth_angry.png`
- `mouth_sad/mask.png` + `mouth_sad/prompt.md` → `../variants/mouth_sad.png`
- `eyes_angry/mask.png` + `eyes_angry/prompt.md` → `../variants/eyes_angry.png`
- `eyes_half_lidded/mask.png` + `eyes_half_lidded/prompt.md` → `../variants/eyes_half_lidded.png`
- `eyes_shy/mask.png` + `eyes_shy/prompt.md` → `../variants/eyes_shy.png`
- `mouth_smile/mask.png` + `mouth_smile/prompt.md` → `../variants/mouth_smile.png`
- `mouth_shy/mask.png` + `mouth_shy/prompt.md` → `../variants/mouth_shy.png`
- `mouth_half_lidded/mask.png` + `mouth_half_lidded/prompt.md` → `../variants/mouth_half_lidded.png`
- `mouth_e/mask.png` + `mouth_e/prompt.md` → `../variants/mouth_e.png`
- `mouth_u/mask.png` + `mouth_u/prompt.md` → `../variants/mouth_u.png`

Create the `variants/` directory in the project and save each full-size result there. Then run `uv run tools/build-sprites.py projects/<name>` from the repository root. It measures outside-mask changes and rejects shifted or redrawn images. Missing variants are skipped. Review the resulting poses again.
