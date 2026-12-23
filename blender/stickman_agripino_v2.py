# Stickman "No se lo preguntó" (Epicteto, Disertaciones I.2).
# Render: blender -b --factory-startup -P blender/stickman_agripino_v2.py -- CARPETA_PNG [frame ... | desde-hasta]
# Dentro de Blender: ejecutar el archivo; crea la escena "Stickman" sin tocar las demás.
import bpy, json, math, os, random, sys
from math import sin, cos, pi, radians

RAIZ = globals().get('RAIZ') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS, DUR = 30, 21.2
GUION = ("En la Roma de Nerón, decir que no podía costarte la cabeza. "
         "El emperador organizaba un espectáculo, y un noble llamado Floro dudaba si actuar en él. "
         "Fue a preguntarle a Agripino. Ve, le respondió. ¿Y tú por qué no vas? "
         "Porque yo ni siquiera me lo pregunto. ¿Qué sí llevas días pensando demasiado?").split()
with open(os.path.join(RAIZ, 'public/stickman/agripino-frases.json'), encoding='utf-8') as fh:
    FRASES = json.load(fh)
TIEMPOS = [w for f in FRASES for w in f]
assert len(TIEMPOS) == len(GUION), (len(TIEMPOS), len(GUION))
PAL = [(a, b, g) for (a, b, _), g in zip(TIEMPOS, GUION)]


def cuando(palabra, n=0):
    return [a for a, _, g in PAL if g.strip('.,¿?').lower() == palabra][n]


# (inicio, x del decorado). Los decorados están separados en x y la cámara salta de uno a otro.
CORTES = [0] + [FRASES[i][0][0] - .1 for i in range(1, 7)] + [DUR]
fr = lambda t: int(round(t * FPS)) + 1

viejo = bpy.data.scenes.get('Stickman')
if viejo:
    for o in list(viejo.objects):
        bpy.data.objects.remove(o)
    bpy.data.scenes.remove(viejo)
sc = bpy.data.scenes.new('Stickman')
if bpy.context.window:
    bpy.context.window.scene = sc
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 16
sc.render.resolution_x, sc.render.resolution_y, sc.render.fps = 1080, 1920, FPS
sc.frame_start, sc.frame_end = 1, fr(DUR)
sc.view_settings.view_transform = 'Standard'
FUENTE = bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf', check_existing=True)

_mats = {}


def mat(hexa):
    if hexa not in _mats:
        m = bpy.data.materials.new('sm_' + hexa)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        e, s = nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeOutputMaterial')
        lin = [((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
               for c in (int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4))]
        e.inputs[0].default_value = (*lin, 1)
        nt.links.new(e.outputs[0], s.inputs[0])
        _mats[hexa] = m
    return _mats[hexa]


NEGRO, BLANCO, ORO = '1B1A1E', 'FFFFFF', 'F2B632'


def nuevo(nombre, datos, padre=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(nombre, datos)
    sc.collection.objects.link(o)
    o.parent, o.location = padre, loc
    return o


def poli(pts, color, padre=None, loc=(0, 0, 0), borde=0):
    """Polígono plano en XZ; `borde` añade la misma forma en línea negra."""
    me = bpy.data.meshes.new('poli')
    me.from_pydata([(x, 0, z) for x, z in pts], [], [range(len(pts))])
    me.materials.append(mat(color))
    o = nuevo('poli', me, padre, loc)
    if borde:
        linea([*pts, pts[0], pts[1]], NEGRO, borde, o)
    return o


def circ(r, a=0, b=360, n=40, ry=None):
    return [(r * cos(radians(a + (b - a) * i / n)), (ry or r) * sin(radians(a + (b - a) * i / n))) for i in range(n)]


def caja(x, z, w, h, color, padre=None, y=0, borde=0):
    return poli([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], color, padre, (x, y, z), borde)


def linea(pts, color, grosor, padre=None, y=0):
    cu = bpy.data.curves.new('linea', 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', grosor, 3, True
    s = cu.splines.new('POLY')
    s.points.add(len(pts) - 1)
    for p, (x, z) in zip(s.points, pts):
        p.co = (x, 0, z, 1)
    cu.materials.append(mat(color))
    return nuevo('linea', cu, padre, (0, y, 0))


def texto(t, size, color, padre=None, loc=(0, 0, 0), borde=0, resalte=None):
    def uno(color):
        cu = bpy.data.curves.new('texto', 'FONT')
        cu.body, cu.size, cu.font = t, size, FUENTE
        cu.align_x, cu.align_y, cu.space_line = 'CENTER', 'CENTER', .95
        cu.materials.append(mat(color))
        o = nuevo('texto', cu, padre, loc)
        o.rotation_euler.x = pi / 2
        return o
    o = uno(color)
    if resalte:
        o.data.materials.append(mat(ORO))
        for i in range(*resalte):
            o.data.body_format[i].material_index = 1
    if not borde:
        return [o]
    # Borde: copias negras alrededor; `offset` y `bevel` dejan picos en la M.
    n = uno(NEGRO)
    copias = [n] + [nuevo('texto', n.data, padre) for _ in range(15)]
    for i, c in enumerate(copias):
        c.location = (loc[0] + borde * cos(i * pi / 8), loc[1] + .12, loc[2] + borde * sin(i * pi / 8))
        c.rotation_euler.x = pi / 2
    return [o] + copias


def clave(o, t, **kw):
    for k, v in kw.items():
        setattr(o, k, v)
        o.keyframe_insert(k, frame=fr(t))


def rebote(u):
    u = min(1, max(0, u))
    return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2


def pop(objs, t0, t1=None, flota=.04):
    """Aparece con rebote en t0, flota y desaparece en t1."""
    for o in objs:
        z0 = o.location.z
        clave(o, 0, scale=(0, 0, 0))
        clave(o, t0 - 1 / FPS, scale=(0, 0, 0))
        fin = t1 or DUR
        for f in range(fr(t0), fr(fin) + 1):
            t = (f - 1) / FPS
            s = max(.001, rebote((t - t0) / .28))
            clave(o, t, scale=(s, s, s))
            o.location.z = z0 + flota * sin(t * 5 + z0)
            o.keyframe_insert('location', index=2, frame=f)
        if t1:
            clave(o, t1 + 1 / FPS, scale=(0, 0, 0))


def globo(t, x, z, w, h, size, padre, t0, t1, cola):
    e = nuevo('globo', None, padre, (x, -1.5, z))
    r = .28
    pts = [(cx + r * cos(radians(a)), cz + r * sin(radians(a)))
           for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (r - w / 2, h / 2 - r, 90), (r - w / 2, r - h / 2, 180), (w / 2 - r, r - h / 2, 270))
           for a in range(a0, a0 + 91, 15)]
    poli(pts, BLANCO, e, borde=.05)
    linea([(cola * .3 - .16, -h / 2), (cola, -h / 2 - .5), (cola * .3 + .16, -h / 2)], NEGRO, .05, e)
    poli([(cola * .3 - .16, .08 - h / 2), (cola, -h / 2 - .45), (cola * .3 + .16, .08 - h / 2)], BLANCO, e, (0, -.1, 0))
    texto(t, size, NEGRO, e, (0, -.2, 0))
    pop([e], t0, t1, .03)


# ---------------------------------------------------------------- muñeco
BASE = dict(x=0, z=0, s=1, a1L=-20, a2L=-10, a1R=20, a2R=10, l1L=-10, l2L=-5, l1R=10, l2R=5,
            lean=0, tilt=0, boca=.5, abre=0, ceja=0, ojo=1, mx=0, mz=0)
d = lambda g: (sin(radians(g)), -cos(radians(g)))
R = .5  # radio de la cabeza


class Muneco:
    def __init__(self, padre, y=0, toga=None, laurel=False, barba=False):
        self.raiz = nuevo('muneco', None, padre, (0, y, 0))
        self.y, self.ancho = y, .15 if toga else 0
        L = lambda n, y, g=.075: linea([(0, 0)] * n, NEGRO, g, self.raiz, y)
        self.piernas, self.torso, self.brazos = [L(3, .05), L(3, .05)], L(2, 0), [L(3, -.3), L(3, -.3)]
        self.pecho = nuevo('pecho', None, self.raiz)
        if toga:
            forma = [(-.17, 1.08), (.17, 1.08), (.42, -.22), (-.42, -.22)]
            poli(forma, toga, self.pecho, (0, -.12, 0), .045)
            linea([(-.14, 1.0), (.33, .1)], ORO, .045, self.pecho, -.2)
        c = self.cabeza = nuevo('cabeza', None, self.raiz, (0, -.4, 0))
        poli(circ(R + .035), NEGRO, c, (0, .02, 0))
        poli(circ(R - .05), BLANCO, c)
        if barba:
            poli(circ(R - .05, 195, 345) + [(.3, -.02), (.16, -.12), (-.16, -.12), (-.3, -.02)], 'BDB8B2', c, (0, -.02, 0))
        if laurel:
            for i, a in enumerate(range(15, 166, 15)):
                h = poli(circ(.15, n=16, ry=.065), '4E9A3B', c, (R * cos(radians(a)), -.06 - i * .001, R * sin(radians(a)) + .02), .015)
                h.rotation_euler.y = -radians(a + (60 if a < 90 else 120))
        self.ojos = [poli(circ(.068, n=20, ry=.09), NEGRO, c, (0, -.08, 0)) for _ in 'LR']
        self.cejas = [linea([(-.1, 0), (.1, 0)], NEGRO, .025, c, -.09) for _ in 'LR']
        self.boca = linea([(0, 0)] * 7, NEGRO, .028, c, -.08)
        self.hoyo = poli(circ(.12, n=24), NEGRO, c, (0, -.12, -.2))
        self.agarra = []

    def pon(self, p, f, t):
        def pts(o, ps):
            for pt, (x, z) in zip(o.data.splines[0].points, ps):
                pt.co = (x, 0, z, 1)
                pt.keyframe_insert('co', frame=f)

        def k(o, **kw):
            for n, v in kw.items():
                setattr(o, n, v)
                o.keyframe_insert(n, frame=f)
        # La cadera sale de las piernas: el pie más bajo siempre toca el suelo.
        hip = max(.75 * (cos(radians(p[f'l1{q}'])) + cos(radians(p[f'l2{q}']))) for q in 'LR') + .07
        largo = 1.1 + .025 * sin(t * 4.5 + self.y * 7)
        ux, uz = sin(radians(p['lean'])), cos(radians(p['lean']))
        cuello = (largo * ux, hip + largo * uz)
        hombro = (cuello[0] - .16 * ux, cuello[1] - .16 * uz)
        self.manos = {}
        for i, q in enumerate('LR'):
            a, b = d(p[f'l1{q}']), d(p[f'l2{q}'])
            rod = (a[0] * .75, hip + a[1] * .75)
            pts(self.piernas[i], [(0, hip), rod, (rod[0] + b[0] * .75, rod[1] + b[1] * .75)])
            a, b = d(p[f'a1{q}']), d(p[f'a2{q}'])
            lado = self.ancho * (-1, 1)[i]
            h = (hombro[0] + lado * uz, hombro[1] - lado * ux)
            codo = (h[0] + a[0] * .62, h[1] + a[1] * .62)
            self.manos[q] = (codo[0] + b[0] * .6, codo[1] + b[1] * .6)
            pts(self.brazos[i], [h, codo, self.manos[q]])
        pts(self.torso, [(0, hip), cuello])
        k(self.pecho, location=(0, 0, hip), rotation_euler=(0, radians(p['lean']), 0))
        g = radians(p['lean'] + p['tilt'])
        self.tope = (cuello[0] + .47 * sin(g), cuello[1] + .47 * cos(g))
        k(self.cabeza, location=(self.tope[0], -.4, self.tope[1]), rotation_euler=(0, g, 0))
        abierto = .24 if (t * 1.0 + self.y) % 2.3 < .1 else max(.24, p['ojo'])  # parpadeo
        for i, l in enumerate((-1, 1)):
            k(self.ojos[i], location=(l * .17 + p['mx'] * .1, -.08, .07 + p['mz'] * .08), scale=(min(1.3, max(1, abierto)), 1, abierto))
            k(self.cejas[i], location=(l * .18 + p['mx'] * .08, -.09, .26 + .05 * abs(p['ceja'])),
              rotation_euler=(0, radians(l * 22 * p['ceja']), 0))
        w = .17
        pts(self.boca, [(w * u + p['mx'] * .06, -.2 + .1 * p['boca'] * (u * u - .5)) for u in (-1, -.66, -.33, 0, .33, .66, 1)])
        h = max(.001, p['abre'])
        k(self.boca, scale=(.001 if h > .05 else 1,) * 3)
        k(self.hoyo, location=(p['mx'] * .06, -.12, -.2), scale=(.6 + .4 * h if h > .05 else .001, 1, h))
        for o, q, dx, dz in self.agarra:
            k(o, location=(self.manos[q][0] + dx, o.location.y, self.manos[q][1] + dz))
        k(self.raiz, location=(p['x'], self.y, SUELO + p['z']), scale=(p['s'],) * 3)

    def anima(self, t0, t1, claves, extra=None):
        for f in range(fr(t0), fr(t1) + 1):
            t = (f - 1) / FPS
            act = dict(BASE)
            for tk, pose in claves:
                if t >= tk:
                    u = 1 if tk <= t0 else rebote((t - tk) / pose.get('en', .3))
                    act = {n: v + (pose.get(n, v) - v) * u for n, v in act.items()}
            if extra:
                extra(t, act)
            self.pon(act, f, t)


def habla(t, *tramos):
    return next((.25 + .75 * abs(sin(t * 15)) for a, b in tramos if a <= t <= b), 0)


SUELO = -1.6


def decorado(i, cielo, suelo):
    e = nuevo(f'decorado{i}', None, None, (i * 40, 0, 0))
    caja(0, -12, 24, 24, cielo, e, 6)
    caja(0, -14, 24, 14 + SUELO + .1, suelo, e, 5)
    linea([(-12, SUELO + .1), (12, SUELO + .1)], NEGRO, .035, e, 4.9)
    return e


def columna(x, e, h=4.2, color='F6EBD8', y=4):
    for dx, dz, w, hh in ((0, 0, .62, h), (0, 0, .95, .22), (0, h, .95, .25)):
        caja(x + dx, SUELO + .1 + dz, w, hh, color, e, y - (.05 if w > .9 else 0), .035)
    for dx in (-.14, .14):
        linea([(x + dx, SUELO + .55), (x + dx, SUELO + h - .15)], 'CDB994', .025, e, y - .06)


C = CORTES
# ---------------------------------------------------------------- 1. "...costarte la cabeza"
e = decorado(0, 'F4A65A', 'D9823B')
poli(circ(1.9), 'FFD27A', e, (0, 5.5, 1.2))
for x in (-2.5, 0, 2.5):
    columna(x, e, 3.6)
caja(-1.4, SUELO + .1, 1.7, .8, '9C2F2B', e, 1, .05)
neron = Muneco(e, 0, 'A3262A', laurel=True)
no, corta = cuando('no'), cuando('costarte')
neron.anima(0, C[1], [(0, dict(x=-1.4, z=.8, s=.82, boca=-.8, ceja=-1, mx=1)),
                      (.35, dict(a1R=80, a2R=95)), (corta, dict(a1R=125, a2R=165, boca=.9))])
reo = Muneco(e, -.6, '8C8F99')


def f_reo(t, p):
    if no - .35 < t < corta:
        p['tilt'] += 14 * sin(t * 24)
        p['mx'] = sin(t * 24)
        p['a2R'] += 25 * sin(t * 24)
    if t > corta + .15:
        p['x'] += .03 * sin(t * 70)


reo.anima(0, C[1], [(0, dict(x=1.2, s=.95, boca=-.2, mx=-1)), (no - .35, dict(a1R=60, a2R=165, boca=-.7)),
                    (corta + .1, dict(mx=0, mz=1, ojo=1.5, abre=1, ceja=1, a1L=-35, a2L=-150, a1R=35, a2R=150, l1L=-22, l2L=12, l1R=22, l2R=-12))], f_reo)
hacha = nuevo('hacha', None, e, (1.2, -1, 9))
linea([(-.4, .2), (3.2, .95)], '6B4226', .1, hacha, .25)
poli([(-.62, .02), (-.35, -.16), (0, -.22), (.35, -.16), (.62, .02), (.24, .25), (.2, .5), (-.2, .42), (-.24, .25)], 'C9D1DB', hacha, borde=.05)
for f in range(1, fr(C[1]) + 1):
    t = (f - 1) / FPS
    hacha.location.z = 9 + (2.05 - 9) * min(1, max(0, (t - corta) / .2)) ** 2
    hacha.keyframe_insert('location', index=2, frame=f)

# ---------------------------------------------------------------- 2. el espectáculo y la duda
e = decorado(1, '43254A', 'A5683A')
poli([(-.5, 7), (.5, 7), (2.1, SUELO + .1), (-2.1, SUELO + .1)], '6C4173', e, (0, 5.5, 0))
for l in (-1, 1):
    for i in range(4):
        caja(l * (3.1 - i * .38), SUELO + .1, .42, 8, ('B3272D', '8E1C22')[i % 2], e, 3 + i * .01, .03)
for i in range(7):
    poli(circ(.55), ('B3272D', '8E1C22')[i % 2], e, (-2.7 + i * .9, 2.8, 5.0), .035)
neron = Muneco(e, 0, 'A3262A', laurel=True)
lira = nuevo('lira', None, neron.raiz, (0, -.8, 0))
linea([(-.32, .55), (-.36, .1), (-.2, -.25), (.2, -.25), (.36, .1), (.32, .55)], ORO, .06, lira)
linea([(-.42, .45), (.42, .45)], ORO, .045, lira)
for x in (-.12, 0, .12):
    linea([(x, .42), (x, -.22)], 'FFF3C4', .012, lira)
neron.agarra = [(lira, 'R', .12, .12)]
noble, duda, actuar = cuando('noble'), cuando('dudaba'), cuando('actuar')


def f_canta(t, p):
    p['abre'] = .35 + .65 * abs(sin(t * 6))
    p['tilt'] += 9 * sin(t * 4)
    p['a2L'] += 14 * sin(t * 12)


neron.anima(C[1], C[2], [(C[1], dict(s=1.05, ojo=.12, a1L=-105, a2L=-140, a1R=35, a2R=95, ceja=.8)),
                         (noble - .3, dict(x=-1.35, z=.05, s=.68, en=.45))], f_canta)
for i, (x, z) in enumerate(((-1.5, 2.3), (1.5, 2.6), (-1.0, 3.2), (1.2, 1.7))):
    pop(texto('♪', .9, 'FFE08A', e, (x, -1, z)), C[1] + .25 + i * .4, noble - .3, .15)
floro = Muneco(e, -.6, '2F6DB5')


def f_llega(t, p):
    if t < noble + .55:
        ph = t * 14
        p['l1L'], p['l1R'] = 26 * sin(ph), -26 * sin(ph)
        p['l2L'], p['l2R'] = p['l1L'] + 30 * max(0, cos(ph)), p['l1R'] + 30 * max(0, -cos(ph))
    if t > duda:
        p['tilt'] += 8 * sin(t * 3)
        p['a2R'] += 12 * sin(t * 18)
        p['mx'] = sin(t * 3.5)


floro.anima(C[1], C[2], [(C[1], dict(x=4.5, mx=-1)), (noble - .3, dict(x=.95, en=.9)),
                         (duda, dict(a1R=112, a2R=190, a1L=-25, a2L=40, boca=-.6, ceja=1, mz=1))], f_llega)
for i, (x, z, s) in enumerate(((.2, 2.35, .8), (1.0, 2.75, 1.1), (1.7, 2.3, .8))):
    pop(texto('?', s, ORO, e, (x, -1, z), .04), duda + .1 + i * .15, C[2], .1)

# ---------------------------------------------------------------- 3-5. Floro y Agripino
e = decorado(2, 'A8DCEB', 'EACB8F')
poli(circ(.65), 'FFE58A', e, (-1.7, 5.5, 3.4))
for x, z, r in ((1.2, 3.6, .4), (1.65, 3.75, .5), (2.1, 3.6, .38), (-2.6, 2.4, .3), (-2.25, 2.5, .38)):
    poli(circ(r), BLANCO, e, (x, 5.4, z))
for x in (-4.4, -2.6, 2.75, 4.6):
    columna(x, e, 3.0)
caja(1.3, SUELO + .1, 1.2, .62, 'D8CDBB', e, .5, .05)
floro = Muneco(e, -.6, '2F6DB5')
llega = FRASES[2][-1][0] + .1


def f_camina(t, p):
    if t < llega:
        ph = (t - C[2]) * 13
        p['x'] = -3.6 + 2.5 * (t - C[2]) / (llega - C[2])
        p['l1L'], p['l1R'] = 28 * sin(ph), -28 * sin(ph)
        p['l2L'], p['l2R'] = p['l1L'] - 32 * max(0, cos(ph)), p['l1R'] - 32 * max(0, -cos(ph))
        p['a1L'], p['a1R'] = -28 * sin(ph), 28 * sin(ph)
        p['a2L'], p['a2R'] = p['a1L'] + 25, p['a1R'] + 25
    p['abre'] = habla(t, (FRASES[4][0][0], FRASES[4][-1][1]))


floro.anima(C[2], C[5], [(C[2], dict(x=-1.1, mx=1, boca=.1, ceja=.6)), (llega, dict(a1R=55, a2R=95, a1L=-15, a2L=-5)),
                         (C[3] + .3, dict(ojo=1.35, a1R=20, a2R=10, boca=-.5, ceja=1)),
                         (C[4], dict(a1L=-65, a2L=-125, a1R=65, a2R=125, lean=6))], f_camina)
agri = Muneco(e, 0, '3E8E5A', barba=True)
rollo = nuevo('rollo', None, agri.raiz, (0, -.9, 0))
caja(0, -.3, .5, .6, 'FBF0D2', rollo, 0, .035)
for z in (-.32, .32):
    linea([(-.3, z), (.3, z)], '9A6B3A', .05, rollo, -.05)
for z in (-.14, 0, .14):
    linea([(-.16, z), (.16, z)], 'B9A67C', .015, rollo, -.05)
agri.agarra = [(rollo, 'R', -.05, .12)]
ve = cuando('ve')
agri.anima(C[2], C[5], [(C[2], dict(x=1.3, l1L=-88, l2L=0, l1R=-80, l2R=6, a1L=-12, a2L=-60, a1R=-12, a2R=-80, mx=-.7, mz=-1, boca=.2)),
                        (C[3], dict(mz=0, mx=-1)), (ve, dict(a1L=-95, a2L=-88, boca=.6)), (C[4] - .1, dict(a1L=-12, a2L=-60))],
           lambda t, p: p.update(abre=habla(t, (ve, ve + .45))))
globo('Ve.', .35, 2.35, 1.7, 1.05, .8, e, ve, C[4], .5)
globo('¿Y tú?', -.6, 3.2, 2.3, 1.1, .7, e, C[4] + .05, C[5], -.25)

# ---------------------------------------------------------------- 6. "ni me lo pregunto"
e = decorado(3, 'F7B733', 'E08E1B')
rayos = nuevo('rayos', None, e, (.45, 5.5, 1.2))
for i in range(12):
    a, b = radians(i * 30), radians(i * 30 + 15)
    poli([(0, 0), (9 * cos(a), 9 * sin(a)), (9 * cos(b), 9 * sin(b))], 'FFD467', rayos, (0, 0, 0))
clave(rayos, C[5], rotation_euler=(0, 0, 0))
clave(rayos, C[6], rotation_euler=(0, .6, 0))
agri = Muneco(e, -.6, '3E8E5A', barba=True)
ni, preg = cuando('ni'), cuando('pregunto')
agri.anima(C[5], C[6], [(C[5], dict(x=.5, s=1.2, boca=.6, a1L=-45, a2L=25, a1R=45, a2R=-25)),
                        (ni, dict(a1L=-50, a2L=-125, a1R=50, a2R=125, ceja=.7, tilt=8, mz=1)),
                        (preg, dict(a1L=-45, a2L=25, a1R=45, a2R=-25, ojo=.12, boca=1.3, tilt=0, ceja=0, mz=0))],
           lambda t, p: p.update(abre=habla(t, (FRASES[5][0][0], preg + .3))))
floro = Muneco(e, 1, '2F6DB5')
floro.anima(C[5], C[6], [(C[5], dict(x=-1.5, s=.72, mx=1, ceja=1, boca=-.4)),
                         (preg, dict(abre=1.2, ojo=1.5, a1L=-40, a2L=-155, a1R=40, a2R=155))])

# ---------------------------------------------------------------- 7. la piedra del "sí"
e = decorado(4, '223458', '3C527F')
azar = random.Random(4)
for i in range(26):
    poli(circ(azar.uniform(.02, .045), n=10), 'DCE6FF', e, (azar.uniform(-2.7, 2.7), 5.5, azar.uniform(-.9, 4.9)))
tu = Muneco(e, -.6)
piedra = nuevo('piedra', None, e, (0, -.3, 3))
poli([(1.3 * (1 + .07 * sin(i * 2.4)) * cos(i * pi / 9), 1.12 * (1 + .07 * cos(i * 3.1)) * sin(i * pi / 9)) for i in range(18)], '9AA3B2', piedra, borde=.07)
texto('SÍ', 1.35, BLANCO, piedra, (0, -.3, 0), .06)
dias, pens, dem = cuando('días'), cuando('pensando'), cuando('demasiado')
flex = lambda g: dict(l1L=-g, l2L=g * .7, l1R=g, l2R=-g * .7)
tu.anima(C[6], DUR, [(C[6], dict(a1L=-122, a2L=-180, a1R=122, a2R=180, boca=-.6, ceja=1, s=.95, **flex(14))),
                     (dias, dict(**flex(28))), (pens, dict(ojo=1.3, boca=-1, **flex(40))), (dem, dict(mz=.3, abre=.5, **flex(50)))],
         lambda t, p: p.update(x=.025 * sin(t * 45)))
for f in range(fr(C[6]), fr(DUR) + 1):  # la piedra va apoyada en las manos
    sc.frame_set(f)
    puntos = [b.data.splines[0].points[2].co.z for b in tu.brazos]
    piedra.location = (.02 * sin(f * 1.5), -.3, SUELO + .95 * max(puntos) + 1.14)
    piedra.keyframe_insert('location', frame=f)
for i, (x, z) in enumerate(((-1.0, 1.0), (1.05, .8), (-1.15, .4))):
    g = poli([(0, .2), (.09, 0), (.05, -.09), (-.05, -.09), (-.09, 0)], '7FD0FF', e, (x, -1.2, z), .02)
    pop([g], dias + i * .35, None, .12)

# ---------------------------------------------------------------- cámara, título y subtítulos
cam = nuevo('camara', bpy.data.cameras.new('camara'))
cam.data.type, cam.data.clip_end = 'ORTHO', 100
cam.rotation_euler.x = pi / 2
sc.camera = cam
hud = nuevo('hud', None)
# por toma: x, encuadre inicial y final (alto visible; 10 = plano general)
PLANOS = [(0, 10, 9.4), (40, 10, 9.5), (80, 10, 9.4), (80.4, 8.4, 8.1),
          (79.9, 8.7, 8.4), (120, 9, 8.3), (160, 10, 9)]
for f in range(1, fr(DUR) + 1):
    t = (f - 1) / FPS
    i = max(j for j in range(7) if t >= C[j] - 1e-6)
    x, a, b = PLANOS[i]
    u = (t - C[i]) / (C[i + 1] - C[i])
    esc = a + (b - a) * u + .5 * max(0, 1 - (t - C[i]) / .2) ** 2 * (i > 0)
    z = SUELO + .1 + .16 * esc  # el piso no se mueve en pantalla: no pisa los subtítulos
    golpe = .09 * sin(t * 80) * max(0, 1 - abs(t - corta - .3) / .25)
    for o, y in ((cam, -20), (hud, -12)):
        o.location = (x, y, z + golpe)
        o.keyframe_insert('location', frame=f)
    cam.data.ortho_scale = esc
    cam.data.keyframe_insert('ortho_scale', frame=f)
    clave(hud, t, scale=(esc / 10,) * 3)
for o in (cam, hud):  # los saltos entre decorados no se interpolan
    ad = o.animation_data
    for fc in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'


def visible(o, t0, t1):
    for t, oculto in ((0, True), (t0, False), (t1, True)):
        o.hide_render = o.hide_viewport = oculto
        o.keyframe_insert('hide_render', frame=fr(t))
        o.keyframe_insert('hide_viewport', frame=fr(t))


for o in texto('NO SE LO\nPREGUNTÓ', .84, ORO, hud, (0, 0, 3.55), .05):
    visible(o, 0.0, C[1])

grupos = [[]]
for w in PAL:
    if grupos[-1] and (grupos[-1][-1][2][-1] in '.,?' or len(' '.join(g[2] for g in grupos[-1] + [w])) > 24):
        grupos.append([])
    grupos[-1].append(w)
for n, g in enumerate(grupos):
    fin = min([grupos[n + 1][0][0] if n + 1 < len(grupos) else DUR + 1] + [c for c in C[1:-1] if c > g[-1][0]])
    cuerpo, largo, rangos = '', 0, []
    for a, b, w in g:
        w = w.upper()
        if cuerpo:
            salto = largo + 1 + len(w) > 16
            cuerpo += '\n' if salto else ' '
            largo = 0 if salto else largo + 1
        rangos.append((len(cuerpo), len(cuerpo) + len(w)))
        cuerpo += w
        largo += len(w)
    for i, r in enumerate(rangos):
        t0 = g[i][0]
        t1 = g[i + 1][0] if i + 1 < len(g) else fin
        for o in texto(cuerpo, .62, BLANCO, hud, (0, 0, -2.75), .055, r):
            visible(o, t0, t1)

wav = os.path.join(RAIZ, 'public/stickman/agripino.wav')
sc.sequence_editor_create().strips.new_sound('voz', wav, 1, 1)
sc.frame_set(1)
print('STICKMAN OK', len(sc.objects), 'objetos', sc.frame_end, 'frames')

if bpy.app.background and '--' in sys.argv:
    destino, *sueltos = sys.argv[sys.argv.index('--') + 1:]
    sc.render.use_sequencer = False
    sc.render.image_settings.file_format = 'PNG'
    if sueltos and '-' in sueltos[0]:  # tramo, para renderizar en paralelo
        sc.frame_start, sc.frame_end = map(int, sueltos[0].split('-'))
        sc.render.filepath = os.path.join(destino, '####')
        bpy.ops.render.render(animation=True, scene=sc.name)
    else:
        for f in map(int, sueltos):
            sc.frame_set(f)
            sc.render.filepath = os.path.join(destino, f'{f:04d}.png')
            bpy.ops.render.render(write_still=True, scene=sc.name)
