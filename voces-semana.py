# Uso: python voces-semana.py [voice_id]  -> un mp3 por video (guion + CTA) en public/semana/
import os, re, sys, json, html, time, zipfile, urllib.request, urllib.error

VOZ = sys.argv[1] if len(sys.argv) > 1 else '3f45a7fd7a614655a61eb7027b955783'  # "voz de locutor k"
x = zipfile.ZipFile('mente-firme-semana-flow-8s-completo.docx').read('word/document.xml').decode('utf8')
texto = lambda s: html.unescape(''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', s))).strip()

videos = []
for bloque in re.findall(r'<w:tr[ >].*?</w:tr>|<w:p[ >].*?</w:p>', x, re.S):
    celdas = [texto(c) for c in re.findall(r'<w:tc>.*?</w:tc>', bloque, re.S)] or [texto(bloque)]
    m = re.match(r'DÍA (\d) .*?(CORTO|LARGO)', celdas[0])
    if m:
        videos.append((f'dia{m[1]}-{m[2].lower()}', []))
    elif celdas[0] in ('HOOK', 'CUERPO', 'PUENTE', 'FRASE', 'LOOP') or 'CTA' in celdas[0] and len(celdas) == 2:
        videos[-1][1].append(celdas[-1])
assert len(videos) == 14 and all(len(p) == 6 for _, p in videos), [(n, len(p)) for n, p in videos]

os.makedirs('public/semana', exist_ok=True)
for nombre, partes in videos:
    cuerpo = json.dumps({'text': '\n\n'.join(partes), 'reference_id': VOZ, 'format': 'mp3',
                         'mp3_bitrate': 192, 'temperature': 0.4}).encode()
    req = urllib.request.Request('https://api.fish.audio/v1/tts', cuerpo, {
        'Authorization': 'Bearer ' + os.environ['FISH_API_KEY'],
        'Content-Type': 'application/json', 'model': 's2.1-pro-free'})
    for intento in range(4):
        try:
            audio = urllib.request.urlopen(req, timeout=300).read()
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500 or intento == 3:
                sys.exit(f'{nombre}: {e.code} {e.read()[:300]}')
            time.sleep(20)
    with open(f'public/semana/{nombre}.mp3', 'wb') as f:
        f.write(audio)
    print(nombre, len(audio) // 24000, 's', flush=True)  # 192 kbps = 24000 bytes/s
