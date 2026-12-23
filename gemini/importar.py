"""Pasa los dibujos de Gemini al avatar: los alinea con el original y deja opacos solo ojos o labios.
Uso: python gemini/importar.py <marco-aurelio|seneca> <carpeta projects/...>"""
import sys
from pathlib import Path
import cv2, numpy as np

# lip: borde inferior del bigote, de comisura a comisura (por encima no se importa nada); fondo: hasta donde baja el labio inferior
PERSONAJES = {
    'marco-aurelio': dict(rostro='gemini/ROSTRO-ORIGINAL.png', dibujos='Marco aurelio', recorte=(217, 335, 320), espejo=569,
        lip=[(93,176),(130,163),(165,151),(200,140),(235,128),(262,116),(275,109),(290,116),(320,130),(355,143),(395,155),(430,166),(464,177)],
        lados=[(448,206),(412,236),(386,-6),(366,5),(192,5),(172,-6),(146,236),(110,206)],
        fondo=dict(mouth_a=268, mouth_a_half=257, mouth_e=265, mouth_i=246, mouth_o=265, mouth_u=254)),
    'seneca': dict(rostro='Seneca/gemini/ROSTRO-ORIGINAL.png', dibujos='Seneca', recorte=(218, 295, 320), espejo=560,
        lip=[(88,170),(110,153),(150,141),(190,126),(230,112),(262,108),(272,112),(285,108),(318,112),(355,126),(395,141),(432,153),(456,167)],
        lados=[(445,190),(420,215),(385,-6),(365,5),(175,5),(158,-6),(118,215),(95,190)],
        fondo=dict(mouth_a=258, mouth_a_half=241, mouth_e=258, mouth_i=251, mouth_o=255, mouth_u=250)),
}
C = PERSONAJES[sys.argv[1]]; proyecto = Path(sys.argv[2]); X, Y, L = C['recorte']; K = 1280 // L
leer = lambda p: cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_UNCHANGED)
def guardar(p, im): p.parent.mkdir(parents=True, exist_ok=True); cv2.imencode('.png', im)[1].tofile(str(p))
original = leer(Path(C['rostro']))[..., :3].astype(np.float32); gris0 = cv2.cvtColor(original, cv2.COLOR_BGR2GRAY)
fuente = leer(proyecto / 'source.png')

ojo = np.array([(18,100),(35,78),(60,58),(90,46),(130,42),(165,46),(190,62),(212,90),(222,112),(205,135),(170,150),(110,152),(60,140),(30,120)], float)
otro = ojo.copy(); otro[:, 0] = C['espejo'] - otro[:, 0]
OJOS = [p * (1.536, 1.47) + (210, 270) for p in (ojo, otro)]
LABIO = C['fondo']
def labios(n):
    b = LABIO[n]   # en lados, una y menor de 100 se mide desde el labio inferior
    return [np.array(C['lip'] + [(x, y if y > 100 else b + y) for x, y in C['lados']], float) * .908 + (400, 740)]

for n in ('eyes_closed', 'eyes_half', *LABIO):
    v = cv2.resize(leer(Path(C['dibujos'], f'{n}.jpeg')), (1280, 1280), interpolation=cv2.INTER_AREA).astype(np.float32)
    fijo = np.full((1280, 1280), 255, np.uint8)
    if n in LABIO: fijo[820:1040, 420:880] = 0
    else: fijo[290:500, 230:1040] = 0
    W = np.eye(2, 3, dtype=np.float32)
    cc, W = cv2.findTransformECC(gris0, cv2.cvtColor(v, cv2.COLOR_BGR2GRAY), W, cv2.MOTION_AFFINE, (3, 200, 1e-6), fijo, 5)
    assert cc > .98, f'{n}: el rostro no coincide con el original'
    v = cv2.warpAffine(v, W, (1280, 1280), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    v -= np.median((v - original)[fijo > 0], 0)
    m = np.zeros((1280, 1280), np.uint8); cv2.fillPoly(m, [p.round().astype(np.int32) for p in (labios(n) if n in LABIO else OJOS)], 255, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 3.5)
    chico = lambda im: cv2.resize(im, (L, L), interpolation=cv2.INTER_AREA)
    alfa = chico(m).astype(np.uint8); zona = cv2.dilate((alfa > 0).astype(np.uint8), np.ones((13, 13))) > 0   # margen para el difuminado de build-sprites
    salida = fuente.copy(); trozo = salida[Y:Y+L, X:X+L]
    trozo[zona] = np.dstack([chico(v).clip(0, 255).astype(np.uint8), alfa])[zona]
    guardar(proyecto / 'variants' / f'{n}.png', salida)
    mascara = np.full((*fuente.shape[:2], 4), 255, np.uint8); mascara[Y:Y+L, X:X+L, 3][zona] = 0
    guardar(proyecto / 'variant-requests' / n / 'mask.png', mascara)
    print(n, 'coincidencia %.4f' % cc, 'opacos', int((alfa > 250).sum()))
