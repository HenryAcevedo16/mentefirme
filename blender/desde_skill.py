# Abre en Blender un episodio de la skill exportado con --export-lock.
# blender -b --factory-startup -P blender/desde_skill.py -- EPISODIO LUGAR CARPETA_PNG [frame ... | desde-hasta]
import bpy, sys, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(RAIZ, 'RicksClips_Animation_Skill_V1.2')
sys.path.insert(0, os.path.join(SKILL, 'templates'))
from blender_look import lock2
ep, lugar, destino, *fr = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene
K = lock2.build(sc, os.path.join(SKILL, 'episodes', ep), lugar, preset='day', samples=16, motion_blur=False)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.image_settings.file_format = 'PNG'
print('LISTO', len(K['set']), 'objetos', K['motion'], sc.render.engine, sc.view_settings.view_transform)
if fr and '-' in fr[0]:
    sc.frame_start, sc.frame_end = map(int, fr[0].split('-'))
    sc.render.filepath = os.path.join(destino, '####'); bpy.ops.render.render(animation=True)
else:
    for f in map(int, fr):
        sc.frame_set(f); sc.render.filepath = os.path.join(destino, f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
