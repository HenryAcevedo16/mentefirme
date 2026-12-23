# Reel de Agripino v4: como la v3, con la última frase nueva.
# Uso: python blender/montar_agripino_v4.py CARPETA_TEMPORAL   (la carpeta trae mezcla.wav de reel_agripino.py)
import json, os, subprocess, sys
import cv2
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.abspath(sys.argv[1])
os.chdir(RAIZ)
F, W, H, INI = 24, 1080, 1920, 3.9
A = 'audio-cc0/'
S = A + '100-CC0-SFX_0/'
SR = 48000


def pcm(f):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()


# ---- voz: trozos (desde, hasta, pausa posterior) de la toma B y, desde INICIOS, de las tomas A de la v3 y la v4; entre 2.78 y 3.90, y entre 6.50 y 7.00, hay ruidos que se saltan
TROZOS = [(0, 1.80, .22), (2.22, 2.78, .75), (3.90, 5.40, .2), (5.74, 6.16, .55), (7.02, 7.52, .45), (7.90, 8.98, .38),
          (9.48, 11.24, .55), (.04, 2.12, .25), (2.34, 3.72, .4), (.02, .60, .2), (1.02, 3.14, .45), (3.56, 4.16, .25), (4.41, 5.14, .9)]
INICIOS = [0, 7, 9, len(TROZOS)]  # primer trozo de cada toma
TOMAS = [(pcm(f'public/stickman/{f}.mp3'), json.load(open(f'public/stickman/{f}.json', encoding='utf-8'))) for f in ('agripino-v2-b', 'agripino-v3-a', 'agripino-v4-a')]
TOMAS[2][1][:1] = [[.05, .15, 'A'], [.15, .55, 'Floro,']]  # whisper las junta y las pone tarde
TXT = ['Floro tenía que actuar para él. O morir. Le preguntó a Agripino: ¿Voy? Ve. ¿Y tú por qué no vas? Porque yo ni siquiera me lo pregunto.'.split(),
       'El día que le pones precio a quién eres, ya dejaste de ser tú.'.split(),
       'A Floro, decir que no podía costarle la cabeza. ¿Y a ti, qué te cuesta?'.split()]
t, voz, ini, PAL = INI, [], [], []
for n, (a, b, pausa) in enumerate(TROZOS):
    s = TOMAS[sum(n >= i for i in INICIOS[1:3])][0][int(a * SR):int(b * SR)].copy()
    r = int(.012 * SR)
    s[:r] *= np.linspace(0, 1, r)[:, None]
    s[-r:] *= np.linspace(1, 0, r)[:, None]
    voz.append((t, s))
    ini.append(t)
    t += b - a + pausa
DUR = round(t * F) / F
for q, tramo in enumerate(range(*x) for x in zip(INICIOS, INICIOS[1:])):
    pal = TOMAS[q][1][:len(TXT[q])]
    assert q < 2 or len(TOMAS[q][1]) == len(TXT[q])
    for (a, b, _), g in zip(pal, TXT[q]):
        k = max(i for i in tramo if b > TROZOS[i][0] + .1)
        d = ini[k] - TROZOS[k][0]
        PAL.append((max(a, TROZOS[k][0]) + d, min(b, TROZOS[k][1]) + d, g))
viejo = json.load(open('public/stickman/agripino-frases.json', encoding='utf-8'))[0]
PAL = [tuple(x) for x in viejo] + PAL
at = lambda p, n=0: [a for a, _, g in PAL if g.strip('.,:¿?“”').lower() == p][n]
morir, voy, ve, ytu, porque, dia, ya, aflo, yati, que = ini[1], ini[3], ini[4], ini[5], ini[6], ini[7], ini[8], ini[9], ini[11], ini[12]
preg, costar, cuesta = at('pregunto'), at('costarle'), at('cuesta')
sombra = morir - .75

# ---- planos: hasta, clip, entrada, velocidad, zoom inicial y final, centro (x, y), golpe
PLANOS = [
    (INI, 1, 0, 1, 1, 1, .5, .5, 0),
    (sombra, 2, .3, 1, 1.0, 1.1, .55, .5, 0),
    (morir, 6, .35, 1.1, 1.0, 1.0, .5, .5, 0),              # se pone rojo y entra la sombra del hacha
    (ini[2] - .1, 6, 1.18, 1, 1.0, 1.08, .45, .5, 1),       # "O morir"
    (voy - .06, 3, .2, 1, 1.0, 1.1, .5, .55, 0),
    (ve - .14, 3, 1.5, 1, 1.75, 1.85, .25, .57, 0),         # "¿Voy?"
    (ytu - .08, 3, 2.1, 1, 1.75, 1.75, .74, .57, 0),        # "Ve"
    (porque - .1, 3, 4.35, 1, 1.35, 1.5, .33, .55, 0),
    (preg - .06, 4, .3, 1, 1.05, 1.15, .45, .55, 0),
    (dia - .12, 4, 2.0, 1, 1.12, 1.2, .5, .5, 1),           # "pregunto"
    (ya - .06, 7, 0, 1, 1.0, 1.06, .4, .5, 0),              # precio: se pone la máscara
    (aflo - .1, 7, ya - dia + .06, .92, 1.15, 1.3, .42, .5, 1),  # ya no puede quitársela
    (costar - .06, 6, .1, .75, 1.0, 1.06, .45, .5, 0),      # "A Floro...": vuelve el hacha
    (yati - .12, 6, 1.5, 1, 1.12, 1.22, .42, .5, 1),        # "costarle la cabeza"
    (que - .04, 5, .4, 1, 1.0, 1.0, .5, .5, 0),             # "¿Y a ti"
    (cuesta, 5, 1.38, 1, 1.0, 1.06, .5, .5, 0),
    (DUR, 5, 2.04, 1, 1.12, 1.22, .5, .58, 1)]


def cuadros(n):
    c, r = cv2.VideoCapture(f'out/flow-agripino/P{n}.mp4'), []
    while True:
        ok, q = c.read()
        if not ok:
            return r
        r.append(q)


# ---- subtítulos
def hora(x):
    x = max(0, round(x * 100))
    return f'{x // 360000}:{x // 6000 % 60:02d}:{x // 100 % 60:02d}.{x % 100:02d}'


ORO, BLA = r'\c&H2EB4F6&', r'\c&HFFFFFF&'
ass = ['[Script Info]', 'PlayResX: 1080', 'PlayResY: 1920', '[V4+ Styles]',
       'Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV',
       'Style: S,Arial Black,96,&H00FFFFFF,&H001E1614,&H00000000,0,1,9,0,5,60,60,0',
       '[Events]', 'Format: Layer,Start,End,Style,Text',
       f'Dialogue: 0,{hora(0)},{hora(viejo[9][0] - .1)},S,{{\\pos(540,410)\\fs118{ORO}}}NO SE LO\\NPREGUNTÓ']
grupos = [[]]
for p in PAL:
    if grupos[-1] and (grupos[-1][-1][2][-1] in '.,?:' or len(' '.join(g[2] for g in grupos[-1] + [p])) > 17):
        grupos.append([])
    grupos[-1].append(p)
for n, g in enumerate(grupos):
    fin = min(grupos[n + 1][0][0], g[-1][1] + .3) if n + 1 < len(grupos) else DUR
    solo = len(g) == 1 or g[0][2] == 'O'
    for i, p in enumerate(g):
        t1 = g[i + 1][0] if i + 1 < len(g) else fin
        txt = ' '.join('{%s}%s' % (ORO if q is p else BLA, q[2].upper()) for q in g)
        pop = r'\fscx118\fscy118\t(0,90,\fscx100\fscy100)' if i == 0 else ''
        ass.append(f'Dialogue: 0,{hora(p[0])},{hora(t1)},S,{{\\pos(540,1400)\\fs{150 if solo else 96}{pop}}}{txt}')
open(os.path.join(TMP, 'v4.ass'), 'w', encoding='utf-8').write('\n'.join(ass))

# ---- sonido
mez = np.zeros((int(DUR * SR), 2), np.float32)


def pon(s, t0, v=1.0, largo=None):
    s = s[:int(largo * SR)].copy() if largo else s.copy()
    r = min(len(s), int(.04 * SR))
    if largo:
        s[-r:] *= np.linspace(1, 0, r)[:, None]
    i = int(t0 * SR)
    s = s[:len(mez) - i]
    mez[i:i + len(s)] += s * v


pon(pcm(os.path.join(TMP, 'mezcla.wav')), 0, 1, INI)
for x, s in voz:
    pon(s, x)
mus = pcm(A + 'Minstrel_Dance_0.mp3')
pon(mus[int(INI * SR):], INI, .2, sombra - INI)                                      # silencio en "O morir"
pon(mus[int(ini[2] * SR):], ini[2] - .1, .2, voy + .3 - ini[2] + .1)                 # y antes de "Ve"
pon(mus[int(ytu * SR):], ytu, .2, porque - .1 - ytu)                                 # y mientras responde
pon(pcm(A + 'Exploration_0.mp3'), dia - .1, .22, DUR - dia + .1)
for f, x, v in ((A + 'whoosh2_0.wav', sombra, .45), (S + 'slam_01.ogg', morir - .04, .7), (S + 'slam_04.ogg', ya - .06, .5), (S + 'plop_01.ogg', voy, .45), (S + 'plop_02.ogg', ve, .5), (S + 'gong_01.ogg', preg - .04, .4),
                (A + 'whoosh2_0.wav', ini[2] - .3, .3), (A + '80-CC0-RPG-SFX_0/stones_01.ogg', que, .5), (A + 'whoosh2_0.wav', aflo, .4), (S + 'slam_01.ogg', costar - .04, .55), (S + 'slam_03.ogg', cuesta, .8)):
    pon(pcm(f), x, v, 2.0)
wav = os.path.join(TMP, 'v4.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', wav], input=mez.tobytes(), check=True)
med = subprocess.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(med[med.rindex('{'):med.rindex('}') + 1])
norma = 'loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset},aresample=48000'.format(**j)

# ---- imagen
sal = 'out/reel-agripino-v4.mp4'
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(F), '-i', '-', '-i', wav,
                       '-vf', 'ass=v4.ass,format=yuv420p', '-af', norma, '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-c:a', 'aac', '-b:a', '192k',
                       '-movflags', '+faststart', '-shortest', os.path.abspath(sal)], stdin=subprocess.PIPE, cwd=TMP)
clips = {n: cuadros(n) for n in range(1, 8)}
azar, t0 = np.random.default_rng(3), 0
for t1, n, ent, vel, z0, z1, cx, cy, golpe in PLANOS:
    a, b = round(t0 * F), round(t1 * F)
    assert b > a, (t0, t1)
    for q in range(a, b):
        k = (q - a) / F
        im = clips[n][min(len(clips[n]) - 1, max(0, int((ent + k * vel) * F + .5)))]
        z, dx, dy = z0 + (z1 - z0) * (q - a) / (b - a), 0, 0
        if golpe and k < .35:
            f = 1 - k / .35
            z += .1 * f
            dx, dy = azar.uniform(-1, 1, 2) * 22 * f
        if z > 1:
            x = min(max(cx, .5 / z), 1 - .5 / z) * W
            y = min(max(cy, .5 / z), 1 - .5 / z) * H
            im = cv2.warpAffine(im, np.float32([[z, 0, W / 2 - z * x + dx], [0, z, H / 2 - z * y + dy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        ff.stdin.write(im.tobytes())
    t0 = t1
ff.stdin.close()
assert ff.wait() == 0
print('LISTO', sal, DUR, 's;', len(PLANOS), 'planos')
print(' '.join(f'{g}@{a:.2f}' for a, _, g in PAL[12:]))
