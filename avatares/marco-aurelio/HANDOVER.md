# Marco Aurelio: notas
- `work/hacer_rig.py` genera `rig.draft.json`; `work/construir.sh` valida, crea capas y poses. Ojo: si editas el rig en Studio, ese script lo sobrescribiria.
- `movimiento.js`: ritmo calmado (respiracion 6 s, parpadeo 4-6 s, giro max. 5,5 de 30). `calma.html`: vista con ese ritmo.
- Boca: habla. `variants/` sale de `mentefirme/gemini/importar.py`; solo son opacos labios y ojos, para que bigote y barba no cambien.
- Cuerpo: `body.hip.shift = 0` y `body.maxRoll = 0` porque los brazos estan cortados por el borde.
- Pendiente: restos blancos del fondo original entre algunos rizos y junto a la manga izquierda (source.png).
