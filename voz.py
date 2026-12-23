"""Genera la voz de voz-config.json con Fish Audio, mas los tiempos de cada palabra.
Uso: python voz.py <salida.mp3> "<texto>" [voz_id]   (escribe tambien <salida>.json; no regenera si ya existe)"""
import base64, json, os, sys, urllib.request, urllib.error
from pathlib import Path

salida, texto = Path(sys.argv[1]), sys.argv[2]
cfg = json.loads(Path(__file__).with_name('voz-config.json').read_text(encoding='utf-8'))
if cfg['modelo'] not in ('s3-pro-free', 's3-pro'):   # un nombre mal escrito se cobra como s3-pro
    sys.exit('modelo desconocido: ' + cfg['modelo'])
if salida.exists():
    sys.exit(f'{salida} ya existe; no se vuelve a generar')
pedido = urllib.request.Request('https://api.fish.audio/v1/tts/stream/with-timestamp',
    json.dumps({'text': texto, 'reference_id': sys.argv[3] if len(sys.argv) > 3 else cfg['voz_id'], 'format': 'mp3', 'prosody': {'speed': cfg['velocidad']}}).encode(),
    {'Authorization': 'Bearer ' + os.environ['FISH_API_KEY'], 'Content-Type': 'application/json', 'model': cfg['modelo']})
audio, partes = b'', {}
try:
    with urllib.request.urlopen(pedido, timeout=90) as r:
        for linea in r:
            if not linea.startswith(b'data:'):
                continue
            e = json.loads(linea[5:])
            audio += base64.b64decode(e['audio_base64'])
            if e['alignment']:
                partes[e['chunk_seq']] = [{'texto': s['text'], 'inicio': round(s['start'] + e['chunk_audio_offset_sec'], 3),
                    'fin': round(s['end'] + e['chunk_audio_offset_sec'], 3)} for s in e['alignment']['segments']]
except urllib.error.HTTPError as e:
    sys.exit(f'Fish Audio respondio {e.code}: {e.read()[:300].decode(errors="replace")}')
salida.write_bytes(audio)
palabras = [p for k in sorted(partes) for p in partes[k]]
salida.with_suffix('.json').write_text(json.dumps({'texto': texto, 'palabras': palabras}, ensure_ascii=False, indent=1), encoding='utf-8')
print(salida, len(audio), 'bytes,', len(palabras), 'palabras con tiempo')
