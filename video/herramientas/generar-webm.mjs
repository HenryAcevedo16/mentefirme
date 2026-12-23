// Exporta los fotogramas PNG transparentes de marco-idle.webm (bucle.mjs) o de una escena hablada (la que genera labios.mjs). Lee Mesh Avatar Studio por su servidor (npm run dev) y no escribe nada en el.
// Uso: node generar-webm.mjs <carpeta mesh-avatar-studio> <texturas limpias> <salida> <bucle.mjs|escena.mjs> [desde] [hasta]   (varios tramos a la vez dan lo mismo que uno solo)
import fs from 'node:fs'; import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
const [, , estudio, limpias, salida, guion, desde = 0, hasta] = process.argv, url = 'http://127.0.0.1:5173', personaje = process.env.PERSONAJE ?? 'marco-aurelio';
const { chromium } = createRequire(estudio + '/package.json')('playwright');
const { FOTOGRAMAS } = await import(new URL(guion, import.meta.url));
const FPS = 30, VUELTAS_PREVIAS = 3;
// La brisa del motor no se repite cada 8 s: se redondea cada frecuencia a un numero entero de ciclos.
const hz = n => (2 * Math.PI * n / 8).toFixed(9);
const BRISA = { 'physics.js': [['t * 1.3)', 2], ['t * 3.1)', 4], ['t * 4.7 +', 6], ['this.time * 1.3 +', 2], ['this.time * 2.9 +', 4]],
  'cloth.js': [['t * 1.1)', 1], ['t * 2.3)', 3]] };
const PAGINA = `<!doctype html><style>html,body{margin:0}canvas{display:block;width:1080px;height:1920px}</style><canvas id="a"></canvas><script type="module">
import { createMeshAvatar } from '/packages/runtime/src/index.ts'; import * as guion from './__guion/${guion}';
const rig = await (await fetch('./rig.json')).json(), c = document.getElementById('a');
const m = await createMeshAvatar(c, { rig, assetsBase: './built/', manual: true }); m.setAutoIdle(false); m.setAutoMotion(false);
let n = -${VUELTAS_PREVIAS * 8 * 60}; const paso = t => { m.setParameters(guion.movimiento(t)); const dt = (guion.ritmo?.(t) ?? 1) / 60; m.advance(dt, 1 / dt); };   // 1/dt: siempre un paso; con 60 fijo, el motor redondea a cero los lentos
window.avanzar = k => { for (let i = 0; i < k; i++) paso(n++ / 60); };
window.foto = () => c.toDataURL('image/png'); window.listo = [c.width, c.height];
</script>`;
fs.mkdirSync(salida, { recursive: true });
const b = await chromium.launch({ channel: 'chromium', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
try {
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 }); let brisas = 0, texturas = 0;
  p.on('pageerror', e => { console.error('error en la pagina:', e.message); process.exitCode = 1; });
  await p.route(/__exportar\.html/, r => r.fulfill({ contentType: 'text/html', body: PAGINA }));
  await p.route(/__guion\/[\w.]+\.mjs/, r => r.fulfill({ contentType: 'text/javascript', path: fileURLToPath(new URL(r.request().url().split('/').pop(), import.meta.url)) }));
  await p.route(/built\/(base|base_cloth)\.png/, r => { texturas++; return r.fulfill({ contentType: 'image/png', path: `${limpias}/${/(base\w*\.png)/.exec(r.request().url())[1]}` }); });
  await p.route(/engine\/(physics|cloth)\.js/, async r => {
    const res = await r.fetch(); let js = await res.text();
    for (const [de, ciclos] of BRISA[/(\w+\.js)/.exec(r.request().url().split('/').pop())[1]]) {
      if (!js.includes(de)) throw new Error('el motor cambio, no encuentro: ' + de);
      js = js.replaceAll(de, de.replace(/\* [\d.]+/, '* ' + hz(ciclos))); brisas++;
    }
    await r.fulfill({ response: res, body: js });
  });
  await p.goto(`${url}/projects/${personaje}/__exportar.html`); await p.waitForFunction('window.listo', null, { timeout: 30000 });
  console.log('lienzo', await p.evaluate('window.listo'), 'texturas limpias', texturas, 'brisas ajustadas', brisas);
  for (let i = 0; i < VUELTAS_PREVIAS * 8; i++) await p.evaluate('avanzar(60)');
  await p.evaluate('avanzar(1)');
  for (let f = 0; f < desde; f++) await p.evaluate(`avanzar(${60 / FPS})`);
  for (let f = +desde; f < (hasta ?? FOTOGRAMAS); f++) {
    const u = await p.evaluate('foto()'); fs.writeFileSync(`${salida}/f${String(f).padStart(4, '0')}.png`, Buffer.from(u.split(',')[1], 'base64'));
    await p.evaluate(`avanzar(${60 / FPS})`);
  }
} finally { await b.close(); }
