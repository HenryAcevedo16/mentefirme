# Reel "No se lo preguntó" montado entero en Blender: decorados, luz, cámara, subtítulos y sonido.
# Los muñecos son los de la skill RicksClips (episodes/agripino, exportados con render.mjs --export-lock).
# Render: blender -b --factory-startup -P blender/reel_agripino.py -- CARPETA [frame ... | desde-hasta | audio | blend]
# Dentro de Blender: ejecutar el archivo; crea las escenas "Reel" y "Reel textos" sin tocar las demás.
import bpy, json, math, os, random, sys
from math import sin, cos, pi, radians
from mathutils import Vector

RAIZ = globals().get('RAIZ') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(RAIZ, 'RicksClips_Animation_Skill_V1.2')
sys.path.insert(0, os.path.join(SKILL, 'templates'))
from blender_look import lock2

FPS, DUR = 30, 21.2
FIN = int(DUR * FPS)
with open(os.path.join(RAIZ, 'public/stickman/agripino-frases.json'), encoding='utf-8') as fh:
    FRASES = json.load(fh)
GUION = ("En la Roma de Nerón, decir que no podía costarte la cabeza. "
         "El emperador organizaba un espectáculo, y un noble llamado Floro dudaba si actuar en él. "
         "Fue a preguntarle a Agripino. Ve, le respondió. ¿Y tú por qué no vas? "
         "Porque yo ni siquiera me lo pregunto. ¿Qué “sí” llevas días pensando demasiado?").split()
TIEMPOS = [w for f in FRASES for w in f]
assert len(TIEMPOS) == len(GUION), (len(TIEMPOS), len(GUION))
PAL = [(a, b, g) for (a, b, _), g in zip(TIEMPOS, GUION)]
T = lambda p, n=0: [a for a, _, g in PAL if g.strip('.,¿?“”').lower() == p][n]
C = [0] + [f[0][0] - .1 for f in FRASES[1:]] + [DUR]
fr = lambda t: int(round(t * FPS))
R = random.Random(7)


def escena(nombre):
    v = bpy.data.scenes.get(nombre)
    if v:
        for o in list(v.objects):
            bpy.data.objects.remove(o)
        bpy.data.scenes.remove(v)
    s = bpy.data.scenes.new(nombre)
    s.render.resolution_x, s.render.resolution_y, s.render.fps = 1080, 1920, FPS
    s.frame_start, s.frame_end = 0, FIN - 1
    s.render.engine = 'BLENDER_EEVEE'
    s.view_settings.view_transform = 'Standard'
    return s


tx, sc = escena('Reel textos'), escena('Reel')
if bpy.context.window:
    bpy.context.window.scene = sc
FUENTE = bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf', check_existing=True)
SERIF = bpy.data.fonts.load('C:/Windows/Fonts/timesbd.ttf', check_existing=True)

# ---------------------------------------------------------------- materiales
_m = {}


def lin(h):
    return [((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))]


def mat(h, tipo='piedra', escala=1.0):
    """piedra/tela/madera: color con variación suave; losas: ladrillo procedural; luz: emisión; oro: metal."""
    k = (h, tipo, escala)
    if k in _m:
        return _m[k]
    m = bpy.data.materials.new(f'{tipo}_{h}')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out, rgb = N('ShaderNodeOutputMaterial'), lin(h)
    if tipo == 'luz':
        e = N('ShaderNodeEmission')
        e.inputs[0].default_value, e.inputs[1].default_value = (*rgb, 1), escala
        L(e.outputs[0], out.inputs[0])
    else:
        p = N('ShaderNodeBsdfPrincipled')
        p.inputs['Roughness'].default_value = .3 if tipo == 'oro' else .85
        p.inputs['Metallic'].default_value = .55 if tipo == 'oro' else 0
        tc = N('ShaderNodeTexCoord')
        mp = N('ShaderNodeMapping')
        L(tc.outputs['Object'], mp.inputs[0])
        if tipo == 'madera':
            mp.inputs['Scale'].default_value = (1, 6, 1) if escala >= 0 else (6, 6, .8)
        n = N('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = {'madera': 3.5, 'tela': 7}.get(tipo, 2.2), 4
        L(mp.outputs[0], n.inputs['Vector'])
        r = N('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .3, .72
        r.color_ramp.elements[0].color = (*[c * .72 for c in rgb], 1)
        r.color_ramp.elements[1].color = (*[min(1, c * 1.1) for c in rgb], 1)
        L(n.outputs[0], r.inputs[0])
        col = r.outputs[0]
        if tipo == 'losas':
            b = N('ShaderNodeTexBrick')
            b.offset = .5
            for s, v in (('Scale', 1), ('Mortar Size', .018), ('Brick Width', escala * 1.5), ('Row Height', escala)):
                b.inputs[s].default_value = v
            b.inputs['Color2'].default_value = (*[c * .84 for c in rgb], 1)
            b.inputs['Mortar'].default_value = (*[c * .42 for c in rgb], 1)
            L(mp.outputs[0], b.inputs['Vector'])
            L(col, b.inputs['Color1'])
            col = b.outputs[0]
        L(col, p.inputs['Base Color'])
        L(p.outputs[0], out.inputs[0])
    _m[k] = m
    return m


# ---------------------------------------------------------------- geometría (metros; X derecha, Y fondo, Z arriba)
LUGAR = None       # empty del lugar que se está construyendo
PARTES = {}


def obj(nombre, datos, loc=(0, 0, 0), padre=None, material=None, escena=None):
    o = bpy.data.objects.new(nombre, datos)
    (escena or sc).collection.objects.link(o)
    o.parent, o.location = padre or LUGAR, loc
    if material and datos:
        datos.materials.append(material)
    if LUGAR:
        PARTES[LUGAR.name].append(o)
    return o


def malla(nombre, v, f, loc, m, **k):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(v, [], f)
    me.update()
    return obj(nombre, me, loc, material=m, **k)


def caja(n, w, d, h, at, m, bisel=.03, **k):
    v = [(x * w / 2, y * d / 2, z * h) for z in (0, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = malla(n, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], at, m, **k)
    if bisel and min(w, d, h) > .08:
        b = o.modifiers.new('bisel', 'BEVEL')
        b.width, b.segments = min(bisel, min(w, d, h) * .3), 2
    return o


def perfil(n, pts, at, m, seg=24, **k):
    """Sólido de revolución: pts = [(radio, altura), ...]. Sirve para columnas, ánforas, braseros y conos."""
    v = [(r * cos(2 * pi * i / seg), r * sin(2 * pi * i / seg), z) for r, z in pts for i in range(seg)]
    f = [(a * seg + i, a * seg + (i + 1) % seg, (a + 1) * seg + (i + 1) % seg, (a + 1) * seg + i) for a in range(len(pts) - 1) for i in range(seg)]
    f += [tuple(reversed(range(seg))), tuple(range((len(pts) - 1) * seg, len(pts) * seg))]
    o = malla(n, v, f, at, m, **k)
    for p in o.data.polygons[:-2]:
        p.use_smooth = True
    return o


def bola(n, r, at, m, sc_=(1, 1, 1), ruido=0, seg=20, **k):
    pts, caras = [], []
    al = seg // 2
    for j in range(al + 1):
        for i in range(seg):
            a, b = 2 * pi * i / seg, pi * j / al
            q = 1 + ruido * (sin(3 * a + 5 * b) * .5 + cos(5 * a - 3 * b) * .5) * sin(b)
            pts.append((r * q * sin(b) * cos(a) * sc_[0], r * q * sin(b) * sin(a) * sc_[1], r * q * cos(b) * sc_[2]))
    for j in range(al):
        for i in range(seg):
            caras.append((j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg))
    o = malla(n, pts, caras, at, m, **k)
    if not ruido:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def placa(n, pts, grosor, at, m, **k):
    """Contorno XZ con grosor en Y."""
    q = len(pts)
    v = [(x, y, z) for y in (-grosor / 2, grosor / 2) for x, z in pts]
    return malla(n, v, [tuple(range(q)), tuple(reversed(range(q, 2 * q)))] + [(i, q + i, q + (i + 1) % q, (i + 1) % q) for i in range(q)], at, m, **k)


def letra(t, tam, at, m, fuente=None, grosor=0, padre=None, esc=None, alin='CENTER'):
    cu = bpy.data.curves.new('texto', 'FONT')
    cu.body, cu.size, cu.font, cu.extrude = t, tam, fuente or FUENTE, grosor
    cu.align_x, cu.align_y, cu.space_line = alin, 'CENTER', .95
    o = obj('texto', cu, at, padre, m, esc)
    o.rotation_euler.x = pi / 2
    return o


def lugar(nombre, x):
    global LUGAR
    LUGAR = None
    PARTES[nombre] = []
    LUGAR = bpy.data.objects.new(nombre, None)
    sc.collection.objects.link(LUGAR)
    LUGAR.location = (x, 0, 0)
    return LUGAR


def clave(o, ruta, frames, valores, idx=0, interp=1):
    lock2._curve(o, ruta, idx, frames, valores, interp)


def anima(o, f0, f1, fn):
    """fn(t) -> dict(loc=, rot=, esc=) en cada fotograma."""
    fs = list(range(f0, f1 + 1))
    filas = [fn(f / FPS) for f in fs]
    for k, ruta in (('loc', 'location'), ('rot', 'rotation_euler'), ('esc', 'scale')):
        if k in filas[0]:
            vals = [v[k] if hasattr(v[k], '__len__') else (v[k],) * 3 for v in filas]
            for i in range(3):
                clave(o, ruta, fs, [v[i] for v in vals], i)


def rebote(u):
    u = min(1, max(0, u))
    return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2


def pop(o, t0, t1, flota=.03, base=None, tam=1.0):
    p = Vector(base or o.location)
    anima(o, fr(t0) - 1, fr(t1), lambda t: dict(
        esc=max(.0001, tam * rebote((t - t0) / .28)) if t0 <= t < t1 - .5 / FPS else .0001,
        loc=(p.x, p.y, p.z + flota * sin((t - t0) * 4 + p.x * 3))))


def visible(o, tramos):
    fs, vs = [0], [0 if tramos[0][0] <= 0 else 1]
    for a, b in tramos:
        fs += [fr(a), fr(b)]
        vs += [0, 1]
    d = dict(zip(fs, vs))
    for ruta in ('hide_render', 'hide_viewport'):
        clave(o, ruta, sorted(d), [d[f] for f in sorted(d)], 0, 0)


MARMOL, ARENA, ROJO, ORO, TINTA = 'F3E6CF', 'DCC59C', 'B3262B', 'F2B632', '1B1A1E'


def columna(x, y, h, r=.42, m=None):
    m = m or mat(MARMOL)
    caja('col_base', r * 3, r * 3, .25, (x, y, 0), mat(ARENA))
    s = 40
    pts = [(r * 1.3, .25), (r * 1.3, .4), (r * 1.02, .46), (r * .98, h * .4), (r * .85, h), (r * .88, h + .05), (r * 1.35, h + .25)]
    o = perfil('columna', pts, (x, y, 0), m, s)
    for i, v in enumerate(o.data.vertices):   # estrías
        if s * 2 <= i < s * 5 and i % 4 in (0, 1):
            v.co.x *= .93
            v.co.y *= .93
    caja('col_abaco', r * 3, r * 3, .22, (x, y, h + .25), mat(ARENA))


def nubes(pts):
    for x, y, z, s in pts:
        for dx, dz, r in ((-.9, 0, .8), (0, .35, 1.1), (1.0, .05, .85), (.3, -.1, .8)):
            bola('nube', r * s, (x + dx * s, y, z + dz * s), mat('FFFFFF', 'luz', .95), (1.25, .5, .8), seg=16)


def cipres(x, y, h=5):
    perfil('cipres', [(.02, .5), (.55, 1.0), (.62, 1.8), (.45, h * .65), (.05, h)], (x, y, 0), mat('4F7A3A', 'tela'), 10)
    perfil('tronco', [(.12, 0), (.1, .9)], (x, y, 0), mat('5A3A22', 'madera'), 8)


def casa(x, y, w, h, col, frente=-1):
    caja('casa', w, 4, h, (x, y, 0), mat(col))
    n = int(w / .3)
    for i in range(n):  # tejas
        a = perfil('teja', [(.16, 0), (.16, 2.9)], (x - w / 2 + .15 + i * w / n, y - 2.35, h - .1), mat('B5532F', 'tela'), 8)
        a.rotation_euler.x = radians(-62)
    for i in (-1, 1):
        caja('ventana', .7, .1, 1.0, (x + i * w * .27, y - 2.0, h * .55), mat('4A2C1A', 'madera'))
        caja('alfeizar', .9, .25, .1, (x + i * w * .27, y - 2.05, h * .55 - .1), mat(MARMOL))
    caja('zocalo', w + .05, 4.1, .7, (x, y, 0), mat('9C4A34'))


def anfora(x, y, s=1, col='C4703C'):
    perfil('anfora', [(a * s, b * s) for a, b in ((.1, 0), (.24, .2), (.32, .5), (.26, .78), (.1, .95), (.1, 1.1), (.16, 1.16))], (x, y, 0), mat(col))


# ================================================================ 1. FORO
lugar('Foro', 0)
caja('suelo', 60, 60, .2, (0, 20, -.2), mat('E2CB9E', 'losas', 1.0), 0)
for s in (-1, 1):
    for i in range(5):
        columna(s * 5.2, 5 + i * 3, 5.2)
    caja('arquitrabe', 1.4, 15, .6, (s * 5.2, 11, 5.67), mat(MARMOL))
    caja('cornisa', 1.8, 15.4, .25, (s * 5.2, 11, 6.27), mat(ARENA))
for k in range(5):
    caja('grada', 15 - k * .7, 7 - k * .5, .3, (0, 24, k * .3), mat(MARMOL if k % 2 else ARENA))
for i in range(6):
    perfil('templo_col', [(.62, 1.5), (.5, 1.7), (.42, 6.2), (.65, 6.5)], (-5 + i * 2, 21.8, 0), mat(MARMOL))
caja('templo_muro', 11, .4, 5, (0, 24.5, 1.5), mat('B9784A'))
caja('templo_puerta', 2, .3, 4, (0, 24.2, 1.5), mat('6A3A22', 'madera'))
caja('friso', 12.6, 5, .9, (0, 23.5, 6.5), mat(MARMOL))
placa('fronton', [(-6.7, 0), (6.7, 0), (0, 2.5)], 5, (0, 23.5, 7.4), mat(ARENA))
bola('fronton_oro', .55, (0, 20.95, 8.3), mat(ORO, 'oro'), (1, .3, 1))
for x in (-8.5, 8.5, -11, 11):
    cipres(x, 19, 6)
nubes([(-9, 45, 17, 2.2), (8, 48, 21, 2.6), (15, 50, 13, 2)])
caja('ped_base', 2.3, 2, .22, (-.95, 6.6, 0), mat(ARENA))
caja('ped_cuerpo', 1.9, 1.6, .75, (-.95, 6.6, .22), mat(ROJO, 'tela'))
caja('ped_filete', 1.96, 1.66, .08, (-.95, 6.6, .28), mat(ORO, 'oro'))
caja('ped_tapa', 2.15, 1.85, .16, (-.95, 6.6, .97), mat(MARMOL))
caja('cartel', 1.25, .05, .42, (-.95, 5.78, .43), mat(ORO, 'oro'))
letra('NERO', .34, (-.95, 5.74, .64), mat('4A2410'), SERIF, .01)


def estandarte(x, y, z=3.2):
    perfil('asta', [(.05, 0), (.05, 4.7)], (x, y + .1, 0), mat('6A4428', 'madera'), 10)
    bola('asta_oro', .13, (x, y + .1, 4.75), mat(ORO, 'oro'))
    b = bpy.data.objects.new('estandarte', None)
    sc.collection.objects.link(b)
    b.parent, b.location = LUGAR, (x, y, z)
    placa('tela', [(-.66, 1.3), (.66, 1.3), (.66, -1.1), (.33, -1.4), (0, -1.1), (-.33, -1.4), (-.66, -1.1)], .03, (0, .02, 0), mat(ORO, 'tela'), padre=b)
    placa('tela2', [(-.58, 1.2), (.58, 1.2), (.58, -1.02), (.33, -1.26), (0, -.98), (-.33, -1.26), (-.58, -1.02)], .03, (0, 0, 0), mat(ROJO, 'tela'), padre=b)
    letra('SPQR', .42, (0, -.03, .75), mat(ORO, 'luz', .9), SERIF, padre=b)
    aro = [(.3 * cos(a) * k, .3 * sin(a) * k) for k, rng in ((1, range(30, 331, 15)), (.78, range(330, 29, -15))) for a in map(radians, rng)]
    placa('laurel', aro, .02, (0, -.02, -.2), mat(ORO, 'luz', .9), padre=b)
    anima(b, 0, FIN, lambda t: dict(rot=(0, 0, .06 * sin(t * 1.3 + x))))


for x in (-2.9, 2.9):
    estandarte(x, 8.6)


def brasero(x, y):
    perfil('brasero', [(.2, 0), (.05, .1), (.05, .75), (.16, .8), (.28, 1.05)], (x, y, 0), mat('4A3A30'), 14)
    for k, (c, r, h) in enumerate((('F0642A', .2, .55), ('FFA928', .14, .42), ('FFE27A', .08, .28))):
        o = perfil('fuego', [(r * .7, 0), (r, .1), (r * .5, h * .6), (.004, h)], (x, y - k * .08, 1.0), mat(c, 'luz', 1.6), 10)
        anima(o, 0, FIN, lambda t, k=k: dict(esc=(1, 1, 1 + .22 * sin(t * 13 + k * 1.7 + x))))


brasero(-2.4, 5.9)
brasero(.42, 6.0)
hacha = bpy.data.objects.new('hacha', None)
sc.collection.objects.link(hacha)
hacha.parent = LUGAR
perfil('mango', [(.07, 0), (.055, 1.2), (.065, 2.7)], (0, 0, 0), mat('7A4A28', 'madera'), 14, padre=hacha)
for k in range(4):
    perfil('cinta', [(.08, 0), (.08, .06)], (0, 0, 1.5 + k * .13), mat(ROJO, 'tela'), 14, padre=hacha)
arco = lambda p0, p1, p2, n=10: [((1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * p1[1] + u * u * p2[1]) for u in (i / n for i in range(n))]
hoja = arco((-.1, .62), (-.35, .5), (-.72, .78)) + arco((-.72, .78), (-.92, .3), (-.72, -.18)) + arco((-.72, -.18), (-.35, .12), (-.1, .06)) + [(-.1, .06), (.18, .1), (.18, .58)]
placa('hoja', hoja, .1, (0, 0, .02), mat('B4BECB', 'oro'), padre=hacha)
placa('filo', arco((-.725, .8), (-.93, .3), (-.725, -.2)) + arco((-.725, -.2), (-.8, .3), (-.725, .8)), .115, (0, 0, .02), mat('F4F8FC', 'luz', 1), padre=hacha)
corta, cabeza = T('costarte'), T('cabeza')


def cae(t):
    u = min(1, max(0, (t - cabeza + .3) / .3))
    q = t - cabeza
    return dict(loc=(1.62, 4.75, 7 * (1 - u * u) + .14), rot=(0, .1 - (.12 * sin(q * 45) * math.exp(-q * 5) if q > 0 else 0), 0))


anima(hacha, 0, fr(C[1]) + 2, cae)


def polvo(x, y, t0, n=12, r0=.6, col='E9D6B0'):
    for i in range(n):
        a, v = 2 * pi * i / n, r0 * R.uniform(.6, 1.2)
        o = bola('polvo', .11, (x, y, .05), mat(col, 'tela'), seg=16)
        anima(o, fr(t0) - 1, fr(t0 + .8), lambda t, a=a, v=v: (lambda u: dict(
            loc=(x + cos(a) * v * (1 - (1 - u) ** 3), y + sin(a) * v * .6 * (1 - (1 - u) ** 3), .06 + u * .35),
            esc=.0001 if t < t0 else max(.0001, 1.3 * sin(pi * min(1, u * .93 + .07)))))(min(1, max(0, (t - t0) / .75))))


polvo(1.1, 4.7, cabeza)

# ================================================================ 2. TEATRO
lugar('Teatro', 100)
caja('tablas', 14, 7, .5, (0, 7.2, -.5), mat('A5683A', 'losas', .35), 0)
caja('frente', 14, .15, .9, (0, 3.68, -.95), mat('6A3A22', 'madera'))
caja('fondo', 16, .3, 8, (0, 10.4, 0), mat('5B3566', 'tela'))
for i in range(4):
    columna(-3.3 + i * 2.2, 9.6, 3.6, .3)
caja('entablado', 9, .9, .5, (0, 9.6, 4.07), mat(MARMOL))
for s in (-1, 1):  # telones con pliegues
    n = 60
    v = [(s * (1.75 + 2.6 * i / n), .16 * sin(i * .95), z) for z in (0, 6) for i in range(n + 1)]
    o = malla('telon', v, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], (0, 6.7, 0), mat(ROJO, 'tela'))
    for p in o.data.polygons:
        p.use_smooth = True
    perfil('cordon', [(.09, 0), (.09, .1)], (s * 1.95, 6.45, 1.7), mat(ORO, 'oro'), 12)
for i in range(9):
    placa('guirnalda', [(.62 * cos(a), .55 * sin(a)) for a in (pi + pi * k / 14 for k in range(15))], .1, (-3.6 + i * .9, 6.3 + .06 * (i % 2), 3.7), mat(('B3262B', '8E1C22')[i % 2], 'tela'))
    placa('fleco', [(.66 * cos(a), .6 * sin(a)) for a in (pi + pi * k / 14 for k in range(15))], .05, (-3.6 + i * .9, 6.42 + .06 * (i % 2), 3.7), mat(ORO, 'oro'))
caja('dintel', 12, .3, 3, (0, 6.35, 3.68), mat('8E1C22', 'tela'))
for i in range(7):  # candilejas
    perfil('candileja', [(.12, 0), (.15, .12)], (-2.4 + i * .8, 3.95, 0), mat(ORO, 'oro'), 12)
    o = perfil('llama', [(.04, 0), (.06, .06), (.004, .2)], (-2.4 + i * .8, 3.95, .12), mat('FFD36A', 'luz', 2), 8)
    anima(o, 0, FIN, lambda t, i=i: dict(esc=(1, 1, 1 + .25 * sin(t * 12 + i * 2))))
publico = []
for i in range(6):  # nucas del público, en sombra
    o = bola('publico', .23, (-1.3 + i * .52, 2.75 + .1 * (i % 2), -.33), mat(('2A1C22', '33222A')[i % 2], 'tela'), (1, 1, 1.08))
    anima(o, 0, FIN, lambda t, i=i, p=o.location.copy(): dict(loc=(p.x, p.y, p.z + .03 * abs(sin(t * 5 + i)))))
lira = bpy.data.objects.new('lira', None)
sc.collection.objects.link(lira)
lira.parent, lira.location = LUGAR, (1.62, 5.9, 0)
perfil('lira_pie', [(.24, 0), (.2, .08), (.07, .14), (.07, .62), (.18, .68)], (0, 0, 0), mat(MARMOL), 16, padre=lira)
for s in (-1, 1):
    placa('lira_brazo', arco((s * .06, 0), (s * .5, .15), (s * .24, .72)) + [(s * .24, .72), (s * .33, .72)] + arco((s * .33, .72), (s * .62, .05), (s * .06, -.09)), .08, (0, 0, .8), mat(ORO, 'oro'), padre=lira)
caja('lira_yugo', .72, .08, .07, (0, 0, 1.4), mat(ORO, 'oro'), padre=lira)
for k in range(5):
    caja('cuerda', .012, .012, .6, (-.14 + k * .07, 0, .8), mat('FFF3C4', 'luz', 1), 0, padre=lira)
noble, duda = T('noble'), T('dudaba')
for i, (x, y, z) in enumerate(((.05, 5.4, 1.75), (1.35, 5.4, 1.95), (.35, 5.3, 2.3), (1.05, 5.3, 2.4))):
    pop(letra('♪♫'[i % 2], .42, (x, y, z), mat(ORO, 'luz', 1.1), bpy.data.fonts.load('C:/Windows/Fonts/seguisym.ttf', check_existing=True), .02), C[1] + .2 + i * .45, C[2], .09)
for i, (x, z, s) in enumerate(((-1.05, 1.95, .4), (-.6, 2.15, .55), (-.12, 1.95, .4))):
    pop(letra('?', s, (x, 5.0, z), mat(ORO, 'luz', 1.1), None, .02), duda + .1 + i * .15, C[2], .05)

# ================================================================ 3-6. CALLE
lugar('Calle', 200)
caja('suelo', 60, 60, .2, (0, 20, -.2), mat('CDB48C', 'losas', .7), 0)
caja('acera', 40, 1.2, .12, (0, 7.2, 0), mat(ARENA))
for x, w, h, c in ((-5.2, 4.2, 4.6, 'E3A05E'), (-.8, 4.2, 3.7, 'EBCB94'), (3.7, 4.4, 5.0, 'D9825A'), (8.4, 4.4, 4.2, 'E6B980'), (-9.8, 4.4, 5.4, 'D98F5C')):
    casa(x, 9.9, w, h, c)
caja('marco', 1.5, .3, 2.5, (.9, 7.8, .1), mat(MARMOL))
caja('puerta', 1.1, .3, 2.2, (.9, 7.7, .1), mat('3E6E86', 'madera'))
bola('aldaba', .07, (1.25, 7.52, 1.2), mat(ORO, 'oro'))
for i in range(8):  # toldo a rayas
    o = placa('toldo', [(0, 0), (.34, 0), (.34, 1.15), (0, 1.15)], .03, (-2.75 + i * .34, 6.7, 2.15), mat((ROJO, MARMOL)[i % 2], 'tela'))
    o.rotation_euler.x = radians(-58)
caja('puesto', 2.6, .8, .85, (-1.4, 6.9, 0), mat('8A5A34', 'madera'))
for i in range(9):
    bola('fruta', .13, (-2.45 + i * .26, 6.65 + .12 * (i % 2), .95 + .1 * (i % 3 == 1)), mat(('D9432F', 'F0A030', '7FA63A')[i % 3], 'tela'), seg=12)
for x, y, s in ((2.25, 6.6, 1), (2.75, 6.9, .8), (-3.4, 6.7, 1.1)):
    anfora(x, y, s)
caja('banco', 1.3, .5, .1, (2.6, 5.9, .42), mat(MARMOL))
for s in (-1, 1):
    caja('banco_pie', .16, .42, .42, (2.6 + s * .45, 5.9, 0), mat(ARENA))
for x in (-7.4, 6.05):
    cipres(x, 7.6, 5.5)
nubes([(-5, 40, 17, 2), (7, 42, 20, 2.4)])
# aves cruzando al fondo
for i in range(4):
    o = placa('ave', [(-.5, .25), (-.2, .3), (0, .05), (.2, .3), (.5, .25), (.2, .18), (0, -.08), (-.2, .18)], .02, (0, 30, 12), mat('3A4A5A', 'luz', 1))
    anima(o, 0, FIN, lambda t, i=i: dict(loc=(-14 + (t - 10) * 2.2 + i * 1.4, 30, 11.5 + .5 * (i % 2) + .2 * sin(t * 3 + i)), esc=(1, 1, .5 + .6 * abs(sin(t * 7 + i)))))

ve, ni, preg = T('ve'), T('ni'), T('pregunto')


def globo(t, x, y, z, w, h, tam, t0, t1, cola):
    g = bpy.data.objects.new('globo', None)
    sc.collection.objects.link(g)
    g.parent, g.location = LUGAR, (x, y, z)
    r = h * .42
    def forma(e):
        a = [(cx + (r + e) * cos(b), cz + (r + e) * sin(b)) for cx, cz, b0 in ((w / 2 - r, h / 2 - r, 0), (r - w / 2, h / 2 - r, 90), (r - w / 2, r - h / 2, 180), (w / 2 - r, r - h / 2, 270)) for b in (radians(b0 + 10 * k) for k in range(10))]
        i = 30
        return a[:i] + [(cola * .3 - .08 - e, -h / 2 - e), (cola, -h / 2 - .2 - 2 * e), (cola * .3 + .08 + e, -h / 2 - e)] + a[i:]
    placa('globo_borde', forma(.03), .01, (0, .02, 0), mat(TINTA, 'luz', 1), padre=g)
    placa('globo_blanco', forma(0), .01, (0, 0, 0), mat('FFFFFF', 'luz', 1), padre=g)
    letra(t, tam, (0, -.02, 0), mat(TINTA, 'luz', 1), padre=g)
    pop(g, t0, t1, .015)


globo('Ve.', .8, 4.6, 2.1, .8, .42, .32, ve, C[4], .12)
globo('¿Y tú?', -.75, 4.6, 2.12, 1.05, .44, .3, C[4] + .08, C[5], -.1)
rayos = bpy.data.objects.new('rayos', None)   # el momento de poder: sol de oro detrás de Agripino
sc.collection.objects.link(rayos)
rayos.parent = LUGAR
for i in range(16):
    a, b = radians(i * 22.5), radians(i * 22.5 + 11.25)
    placa('rayo', [(0, 0), (6 * cos(a), 6 * sin(a)), (6 * cos(b), 6 * sin(b))], .01, (0, 0, 0), mat('FFD877', 'luz', 1), padre=rayos)
placa('disco', [(6 * cos(radians(a)), 6 * sin(radians(a))) for a in range(0, 360, 6)], .01, (0, .06, 0), mat('F4AE2E', 'luz', 1), padre=rayos)
anima(rayos, fr(C[5]) - 1, fr(C[6]) + 1, lambda t: dict(loc=(.7, 6.1, 1.25), rot=(0, (t - ni) * .5, 0), esc=max(.0001, min(1, (t - ni) / .22) ** 2) if t > ni else .0001))

# ================================================================ 7. NOCHE
lugar('Noche', 300)
bola('colina', 9, (0, 9.5, -8.95), mat('4A6396', 'tela'), (2.4, 1.6, 1), seg=64)
for x, y, r in ((-14, 34, 9), (2, 40, 12), (16, 36, 10)):
    bola('monte', r, (x, y, -5), mat('2C3F6E', 'tela'), (1.4, 1, 1), seg=32)
bola('luna', 2.2, (-5.2, 42, 19), mat('FFF3CF', 'luz', 1.25))
for i in range(90):
    bola('estrella', R.uniform(.05, .13), (R.uniform(-24, 24), 46, R.uniform(4, 38)), mat('FFFFFF', 'luz', 1.6), seg=6)
for x, y, h in ((-3.3, 8.6, 3.6), (3.5, 9.2, 4.3), (4.6, 10, 3.2)):
    cipres(x, y, h)
for i in range(26):
    x, y = R.uniform(-2.6, 2.6), R.uniform(4.3, 7.6)
    if abs(x) > .7:
        perfil('hierba', [(.05, 0), (.03, .12), (.002, .3)], (x, y, -.03 - .03 * x * x), mat('5F7FB0', 'tela'), 5)
roca = bpy.data.objects.new('roca', None)
sc.collection.objects.link(roca)
roca.parent = LUGAR
bola('piedra', .62, (0, 0, .5), mat('A3ACBA'), (1.12, .8, .9), .06, 26, padre=roca)
letra('“SÍ”', .42, (0, -.56, .36), mat('FFFFFF', 'luz', 1.1), None, .03, padre=roca)
dias, pens, dem = T('días'), T('pensando'), T('demasiado')


def peso(t):  # cada palabra hace crecer la roca
    s = .55
    for tk, d_ in ((dias, .25), (pens, .3), (dem, .35)):
        s += d_ * rebote((t - tk) / .3) if t > tk else 0
    return dict(loc=(.02 * sin(t * 40), 4.98, 1.62 - .06 * (s - .55)), esc=s, rot=(0, .035 * sin(t * 31), 0))


anima(roca, fr(C[6]) - 1, FIN, peso)
polvo(0, 4.8, dem, 10, .8, 'A9BBDD')

# ================================================================ cámara
pasa = lambda a, b, u: a + (b - a) * u
suave = lambda u: u * u * u * (u * (6 * u - 15) + 10)
FORO, TEATRO, CALLE, NOCHE = 0, 100, 200, 300
# (instante, x del lugar, posición, mira, duración del viaje; 0 = corte)
PLANOS = [
    (0, FORO, (-.25, 1.35, 1.3), (-.12, 5.4, 1.62), 0), (1.05, FORO, (.62, 2.2, 1.2), (.55, 5, 1.34), .85), (corta - .1, FORO, (.72, 1.75, 1.05), (.72, 5, 1.42), .5),
    (C[1], TEATRO, (.75, 2.35, 1.2), (.75, 6, 1.35), 0), (noble - .45, TEATRO, (.15, 1.55, 1.15), (.12, 6, 1.45), .8), (duda - .1, TEATRO, (-.42, 2.45, 1.15), (-.5, 5.2, 1.42), .6),
    (C[2], CALLE, (-.05, 1.65, 1.15), (0, 5, 1.45), 0), (C[3], CALLE, (.98, 2.7, 1.15), (.95, 5, 1.45), 0), (C[4], CALLE, (-.88, 2.7, 1.15), (-.85, 5, 1.45), 0),
    (C[5], CALLE, (1.0, 2.6, 1.05), (.98, 5, 1.3), 0), (preg + .1, CALLE, (.1, 1.75, 1.05), (.1, 5, 1.42), .45),
    (C[6], NOCHE, (0, 2.3, 1.0), (0, 5, 1.5), 0), (dem - .35, NOCHE, (0, 1.6, .85), (0, 5, 1.72), .7)]
cam = bpy.data.objects.new('camara', bpy.data.cameras.new('camara'))
sc.collection.objects.link(cam)
sc.camera = cam
d = cam.data
d.lens, d.sensor_fit, d.sensor_height, d.clip_end = 24, 'VERTICAL', 36, 300
d.dof.use_dof, d.dof.aperture_fstop = True, .35
cam.rotation_mode = 'XYZ'
CAM, foco, rot = [], [], []
for f in range(FIN + 1):
    t = f / FPS
    i = max(k for k, p in enumerate(PLANOS) if t >= p[0] - 1e-6)
    t0, ox, p, m, v = PLANOS[i]
    p, m = Vector(p), Vector(m)
    if v:
        u = suave(min(1, (t - t0) / v))
        p, m = Vector(PLANOS[i - 1][2]).lerp(p, u), Vector(PLANOS[i - 1][3]).lerp(m, u)
    base = max(q[0] for q in PLANOS[:i + 1] if not q[4])
    p = p + (m - p).normalized() * (.05 * (t - base))              # empuje lento: la cámara nunca se queda muerta
    for g, a in ((cabeza, .05), (dem, .03)):
        if 0 <= t - g < .4:
            p = p + Vector((sin(t * 95), 0, cos(t * 83))) * a * (1 - (t - g) / .4) ** 2
    CAM.append(dict(f=f, pos=(p.x + ox, p.y, p.z)))
    rot.append((m - p).to_track_quat('-Z', 'Y').to_euler('XYZ'))
    foco.append(max(1.5, 4.95 - p.y))
fs = list(range(FIN + 1))
for k in range(3):
    clave(cam, 'location', fs, [c['pos'][k] for c in CAM], k, 0)
    clave(cam, 'rotation_euler', fs, [r[k] for r in rot], k, 0)
clave(d, 'dof.focus_distance', fs, foco, 0, 0)

# ================================================================ muñecos de la skill
LUGAR = None
paso = lambda t, t0, t1, a, b: pasa(a, b, min(1, max(0, (t - t0) / (t1 - t0))))
llega = FRASES[2][-1][0] + .35
DONDE = {  # posición de cada muñeco en cada instante
    'reo': lambda t: (.6, 4.8, 0),
    'neron': lambda t: (-.95, 6.6, 1.13) if t < C[1] else (TEATRO + .75, 6, 0),
    'floro': lambda t: (TEATRO + paso(t, noble - .3, noble + .75, -3.2, -.55), 5.2, 0) if t < C[2] else (CALLE + (paso(t, C[2], llega, -1.75, -.62) if t < C[5] else -.72), 5 if t < C[5] else 5.2, 0),
    'agripino': lambda t: (CALLE + .7, 5, 0),
    'tu': lambda t: (NOCHE, 5, 0)}
VISTO = {'reo': (0, C[1]), 'neron': (0, C[2]), 'floro': (C[1], C[6]), 'agripino': (C[2], C[6]), 'tu': (C[6], DUR + 1)}
for quien, donde in DONDE.items():
    lock = os.path.join(SKILL, 'episodes/agripino/m_' + quien, 'out/lock')
    K = lock2.card(sc, lock, quien, CAM, self_lit=.62)
    o = K['object']
    hk = .55 * 1.7
    X, giro, inc = [], [], []
    for c in CAM:
        q = donde(c['f'] / FPS)
        dx, dy = c['pos'][0] - q[0], c['pos'][1] - q[1]
        X.append(q)
        giro.append(math.atan2(dx, -dy))
        inc.append(-math.atan2(c['pos'][2] - q[2] - hk, math.hypot(dx, dy)))
    for k in range(3):
        clave(o, 'location', fs, [q[k] for q in X], k, 0)
    clave(o, 'rotation_euler', fs, inc, 0, 0)
    clave(o, 'rotation_euler', fs, giro, 2, 0)
    visible(o, [VISTO[quien]])

for nombre, t0, t1 in (('Foro', 0, C[1]), ('Teatro', C[1], C[2]), ('Calle', C[2], C[6]), ('Noche', C[6], DUR + 1)):
    for o in PARTES[nombre]:
        visible(o, [(t0, t1)])

# ================================================================ luz por lugar
def por_lugar(o, ruta, vals, idx=0):
    clave(o, ruta, [0, fr(C[1]), fr(C[2]), fr(C[6])], vals, idx, 0)


def foco_luz(n, tipo, loc, mira, color, tam):
    l = bpy.data.lights.new(n, tipo)
    o = bpy.data.objects.new(n, l)
    sc.collection.objects.link(o)
    o.location, l.color = loc, color
    o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if tipo == 'SUN':
        l.angle = tam
    elif tipo == 'SPOT':
        l.spot_size, l.spot_blend, l.shadow_soft_size = tam, .5, .3
    else:
        l.shadow_soft_size = tam
    return o


sol = foco_luz('sol', 'SUN', (-5, -4, 8), (0, 5, 0), (1, .93, .82), .03)
por_lugar(sol.data, 'energy', [3.6, .6, 3.6, 0])
rell = foco_luz('relleno', 'SUN', (5, -6, 4), (0, 5, 1), (.75, .84, 1), .5)
por_lugar(rell.data, 'energy', [.9, 1.0, .9, .55])
s1 = foco_luz('foco_neron', 'SPOT', (TEATRO + .4, 2.5, 6.5), (TEATRO + .75, 6, .8), (1, .86, .62), radians(38))
s2 = foco_luz('foco_floro', 'SPOT', (TEATRO - 1.2, 2.2, 6.5), (TEATRO - .55, 5.2, .8), (.78, .87, 1), radians(32))
clave(s1.data, 'energy', [0, fr(duda), fr(duda) + 8], [2600, 2600, 900])
clave(s2.data, 'energy', [0, fr(noble) - 9, fr(noble)], [0, 0, 1900])
foco_luz('candilejas', 'POINT', (TEATRO, 3.6, .5), (TEATRO, 5, 1), (1, .7, .35), .6).data.energy = 60
foco_luz('luna_luz', 'SPOT', (NOCHE - 4, 1, 7), (NOCHE, 5, 1), (.72, .82, 1), radians(50)).data.energy = 2300
foco_luz('contraluz', 'SPOT', (NOCHE + 3, 9, 5), (NOCHE, 5, 1.4), (1, .85, .6), radians(45)).data.energy = 700
w = bpy.data.worlds.new('Reel cielo')
sc.world = w
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
ow, bg, tc, sep, mx = (nt.nodes.new(x) for x in ('ShaderNodeOutputWorld', 'ShaderNodeBackground', 'ShaderNodeTexCoord', 'ShaderNodeSeparateXYZ', 'ShaderNodeValToRGB'))
nt.links.new(tc.outputs['Generated'], sep.inputs[0])
nt.links.new(sep.outputs[2], mx.inputs[0])
nt.links.new(mx.outputs[0], bg.inputs[0])
nt.links.new(bg.outputs[0], ow.inputs[0])
mx.name = 'cielo'
mx.color_ramp.elements[1].position = .55
CIELO = {0: ('FBDDB0', '4C93DB'), 1: ('3A2140', '1E1024'), 2: ('CFEAF6', '4FA4E0'), 3: ('41588F', '141F42')}
for e in (0, 1):
    for k in range(3):
        clave(nt, f'nodes["cielo"].color_ramp.elements[{e}].color', [0, fr(C[1]), fr(C[2]), fr(C[6])], [lin(CIELO[q][e])[k] for q in range(4)], k, 0)
bg.inputs[1].default_value = .85

ee = sc.eevee
for k, v in (('taa_render_samples', 12), ('use_raytracing', False), ('use_shadows', True), ('shadow_ray_count', 1), ('shadow_step_count', 4)):
    if hasattr(ee, k):
        setattr(ee, k, v)

# ================================================================ textos (escena aparte: sin desenfoque ni luz)
tx.render.film_transparent = True
tx.eevee.taa_render_samples = 8
tc_ = bpy.data.objects.new('camara textos', bpy.data.cameras.new('camara textos'))
tx.collection.objects.link(tc_)
tx.camera = tc_
tc_.data.type, tc_.data.ortho_scale, tc_.location, tc_.rotation_euler = 'ORTHO', 10, (0, -10, 0), (pi / 2, 0, 0)
# material 0 = blanco, 1 = oro


def rotulo(t, tam, z, borde, t0, t1, resalte=None, oro=False):
    o = letra(t, tam, (0, 0, z), mat(ORO if oro else 'FFFFFF', 'luz', 1), esc=tx)
    if resalte:
        o.data.materials.append(mat(ORO, 'luz', 1))
        for i in range(*resalte):
            o.data.body_format[i].material_index = 1
    n = letra(t, tam, (0, .1, z), mat(TINTA, 'luz', 1), esc=tx)
    todos = [o, n]
    for i in range(1, 12):
        c = bpy.data.objects.new('borde', n.data)
        tx.collection.objects.link(c)
        todos.append(c)
    for i, c in enumerate(todos[1:]):
        c.location = (borde * cos(i * pi / 6), .1, z + borde * sin(i * pi / 6))
        c.rotation_euler.x = pi / 2
    for c in todos:
        visible(c, [(t0, t1)])
    return todos


rotulo('NO SE LO\nPREGUNTÓ', .86, 3.35, .065, 0, corta - .1, oro=True)
grupos = [[]]
for p in PAL:
    if grupos[-1] and (grupos[-1][-1][2][-1] in '.,?' or len(' '.join(g[2] for g in grupos[-1] + [p])) > 20):
        grupos.append([])
    grupos[-1].append(p)
assert sum(map(len, grupos)) == len(PAL)
for n, g in enumerate(grupos):
    fin = min(grupos[n + 1][0][0], g[-1][1] + .25) if n + 1 < len(grupos) else DUR + 1
    cuerpo, largo, rangos = '', 0, []
    for a, b, p in g:
        p = p.upper()
        if cuerpo:
            salto = largo + 1 + len(p) > 14
            cuerpo += '\n' if salto else ' '
            largo = 0 if salto else largo + 1
        rangos.append((len(cuerpo), len(cuerpo) + len(p)))
        cuerpo += p
        largo += len(p)
    for i, r in enumerate(rangos):
        rotulo(cuerpo, .7, -2.35, .06, g[i][0], g[i + 1][0] if i + 1 < len(g) else fin, r)

# ================================================================ sonido (tiras editables en el secuenciador de "Reel")
A = os.path.join(RAIZ, 'audio-cc0')
S1, S2 = os.path.join(A, '100-CC0-SFX_0'), os.path.join(A, '80-CC0-RPG-SFX_0')
SONIDOS = [  # archivo, instante, volumen, canal, recorte de duración
    (os.path.join(RAIZ, 'public/stickman/agripino.wav'), 0, 1.0, 1, None),
    (os.path.join(A, 'Minstrel_Dance_0.mp3'), 0, .2, 2, DUR),
    (os.path.join(A, 'whoosh2_0.wav'), cabeza - .45, .5, 3, .8), (os.path.join(S1, 'slam_01.ogg'), cabeza, .8, 4, None), (os.path.join(S1, 'metal_03.ogg'), cabeza + .03, .45, 5, None),
    (os.path.join(A, 'laugh-evil-1_0.ogg'), corta + .15, .22, 6, .85),
    (os.path.join(A, 'crowd_shouting_0.ogg'), C[1], .12, 3, noble - C[1]),
    (os.path.join(S1, 'plop_01.ogg'), duda + .1, .5, 4, None), (os.path.join(S1, 'plop_02.ogg'), duda + .25, .5, 5, None), (os.path.join(S1, 'plop_01.ogg'), duda + .4, .5, 6, None),
    (os.path.join(S1, 'plop_02.ogg'), ve, .55, 4, None), (os.path.join(S1, 'plop_01.ogg'), C[4] + .08, .55, 5, None),
    (os.path.join(S1, 'gong_01.ogg'), ni, .3, 6, 2.2), (os.path.join(A, 'oooooooooo.ogg'), preg, .3, 3, None),
    (os.path.join(S2, 'stones_01.ogg'), dias, .5, 4, None), (os.path.join(S2, 'stones_02.ogg'), pens, .6, 5, None), (os.path.join(S1, 'slam_03.ogg'), dem, .7, 6, None)]
tiras = sc.sequence_editor_create().strips
for f, t0, vol, canal, largo in SONIDOS:
    assert os.path.exists(f), f
    s = tiras.new_sound(os.path.basename(f), f, canal, fr(t0))
    s.volume = vol
    if largo:
        s.frame_final_duration = min(s.frame_final_duration, fr(largo))
LUGAR = None
sc.frame_set(0)
print('REEL OK', len(sc.objects), 'objetos', len(tx.objects), 'textos', len(SONIDOS), 'sonidos')

if bpy.app.background and '--' in sys.argv:
    destino, *que = sys.argv[sys.argv.index('--') + 1:]
    if que == ['audio']:
        bpy.context.window.scene = sc
        bpy.ops.sound.mixdown(filepath=os.path.join(destino, 'mezcla.wav'), container='WAV', codec='PCM', format='S16')
    elif que == ['blend']:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RAIZ, 'blender/reel_agripino.blend'))
    else:
        solo = next((x[5:] for x in que if x.startswith('solo=')), '')
        que = [x for x in que if not x.startswith('solo=')]
        for s, pre in ((sc, 'v'), (tx, 't')):
            if solo and pre != solo:
                continue
            bpy.context.window.scene = s   # si no es la escena activa, frame_set no actualiza su animación
            s.render.use_sequencer = False
            s.render.image_settings.file_format = 'PNG'
            s.render.image_settings.color_mode = 'RGBA' if pre == 't' else 'RGB'
            if '-' in que[0]:
                s.frame_start, s.frame_end = map(int, que[0].split('-'))
                s.render.filepath = os.path.join(destino, pre + '####')
                bpy.ops.render.render(animation=True, scene=s.name)
            else:
                for f in map(int, que):
                    s.frame_set(f)
                    s.render.filepath = os.path.join(destino, f'{pre}{f:04d}.png')
                    bpy.ops.render.render(write_still=True, scene=s.name)
