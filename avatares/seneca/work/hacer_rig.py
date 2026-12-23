# Genera rig.draft.json. Coordenadas leidas de la cuadricula ampliada (px de source.png). Mismo esquema que marco-aurelio.
import json, pathlib
E = lambda cx, cy, rx, ry, **k: dict(cx=cx, cy=cy, rx=rx, ry=ry, **k)
rig = {
 "version": 1, "image": {"width": 756, "height": 1344},
 "head": {**E(378, 400, 235, 420), "shiftX": 10, "shiftY": 8, "pivotX": 378, "pivotY": 680, "maxRoll": 0.05,
  "weightBand": [628, 690], "turnBand": [622, 704],
  # la toga del hombro queda fuera: sigue al cuerpo, no a la cabeza
  "weightOutline": [[205,330],[215,245],[275,190],[378,170],[481,190],[542,245],[552,330],[548,440],[525,505],[505,560],[474,592],[468,612],[468,700],[288,700],[288,612],[270,592],[248,560],[232,505],[209,440]],
  "weightFeather": 26},
 # brazos cortados por el borde: el cuerpo no gira ni se desplaza, solo respira
 "body": {"pivotX": 378, "pivotY": 1344, "maxRoll": 0, "breathBand": [740, 1344], "rollBand": [1000, 1344],
  "chest": E(370, 890, 230, 170), "shoulders": [E(130, 720, 130, 120), E(640, 720, 130, 120)],
  "hip": {"shift": 0, "band": [1000, 1344]}},
 "face": {"nose": E(379, 460, 32, 38), "mouth": E(380, 521, 52, 18),
  "eyeA": E(325, 399, 42, 26), "eyeB": E(431, 399, 42, 26),
  "earL": E(243, 430, 16, 48), "earR": E(514, 432, 16, 48),
  "brow": E(378, 373, 100, 11, band=[379, 385]),
  # banda bajo la imagen: la barba nunca baja sola, solo con la cabeza
  "jaw": E(380, 590, 90, 50, band=[1342, 1344])},
 "eyes": [
  {"opening": [[303,400],[307,395],[312,392],[318,390],[324,389],[330,389],[336,391],[341,394],[346,398],[350,402],[344,403],[338,405],[331,406],[323,407],[315,405],[308,403]],
   "roi": [[291,399],[296,394],[302,389],[309,385],[317,383],[331,383],[338,386],[344,390],[350,396],[355,402],[351,406],[344,409],[334,411],[322,412],[311,410],[302,407],[295,403]]},
  {"opening": [[456,400],[452,395],[447,392],[441,390],[434,389],[427,389],[420,391],[414,394],[409,398],[405,402],[411,403],[418,405],[426,406],[434,407],[442,405],[449,403]],
   "roi": [[400,402],[405,396],[411,390],[417,386],[425,383],[438,383],[447,385],[455,389],[461,394],[467,399],[463,403],[456,407],[446,410],[435,412],[423,411],[413,409],[405,406]]}],
 "mouth": {"cx": 380, "cy": 518, "angle": 0, "halfLen": 46, "bow": 0, "area": E(380, 523, 50, 15, angle=0)},
 "cheeks": [[302, 452], [456, 452]],
 "strands": [], "cloth": [],
 "mesh": {"baseCell": 14, "fine": {"x0": 190, "x1": 570, "y0": 180, "y1": 720, "cell": 7}, "handCell": 9, "tasselCell": 6, "eyeBallCell": 3, "eyeCell": 2, "spriteCell": 4, "clothCell": 8},
 "view": {"padTop": 0, "padSide": 0, "gazeCenter": [378, 399], "irisTravel": 5}}
pathlib.Path(__file__).parent.parent.joinpath("rig.draft.json").write_text(json.dumps(rig, indent=1), encoding="utf-8")
