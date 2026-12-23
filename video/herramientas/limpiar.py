"""Quita los restos blancos del fondo original encerrados entre rizos y ropa. Uso: limpiar.py <carpeta built> <salida>"""
import sys, pathlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd

# Zonas revisadas a ojo (x0, y0, x1, y1) en pixeles de marco-aurelio.png: fuera de ellas no se toca nada.
ZONAS = [(394, 213, 420, 229), (526, 305, 542, 322), (199, 373, 212, 391), (545, 375, 557, 391),
         (531, 438, 544, 456), (215, 446, 223, 457), (0, 880, 5, 903), (100, 1185, 113, 1213), (117, 1146, 128, 1158)]
origen, salida = map(pathlib.Path, sys.argv[1:3]); salida.mkdir(parents=True, exist_ok=True)
for nombre in ('base.png', 'base_cloth.png'):
    a = np.array(Image.open(origen / nombre).convert('RGBA')).astype(float)
    antes = a.copy(); zona = np.zeros(a.shape[:2], bool)
    for x0, y0, x1, y1 in ZONAS: zona[y0:y1, x0:x1] = True
    zona[880:903, 0:5] &= np.add.outer(np.arange(880, 903) * 1.0, np.arange(5) * 3.2) < 899.5   # solo fuera de la linea de la manga
    claro = a[..., :3].min(2); neutro = np.ptp(a[..., :3], axis=2) < 45
    semilla = zona & (claro > 165) & neutro & (a[..., 3] > 0)
    halo = nd.binary_dilation(semilla, iterations=2) & zona & (claro > 75) & neutro
    # el borde es mezcla de blanco y linea oscura: se recupera la linea y su opacidad
    opacidad = np.clip((235 - claro) / (235 - 60), 0, 1)
    a[..., 3] = np.where(halo, a[..., 3] * np.where(semilla & (claro > 200), 0, opacidad), a[..., 3])
    a[halo, :3] = (45, 38, 34)
    Image.fromarray(a.round().astype('uint8')).save(salida / nombre)
    print(nombre, 'pixeles cambiados', int((a != antes).any(2).sum()), 'de', a.shape[0] * a.shape[1])
