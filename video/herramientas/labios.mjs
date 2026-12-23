// Forma de la boca a 60 por segundo: vocales del texto, colocadas con el detector de vocales de Mesh Avatar Studio.
// Uso: node labios.mjs <carpeta mesh-avatar-studio> <voz.wav mono 16 bit> <voz.json> <salida escena.mjs>
import fs from 'node:fs'; import { pathToFileURL } from 'node:url';
const [, , estudio, wav, tiempos, salida] = process.argv;
const { createVowelDetector } = await import(pathToFileURL(estudio + '/packages/runtime/src/engine/vowel-detector.ts'));
const b = fs.readFileSync(wav), hz = b.readUInt32LE(24), ini = b.indexOf('data', 12, 'latin1') + 8;
const pcm = Float32Array.from({ length: (b.length - ini) >> 1 }, (_, i) => b.readInt16LE(ini + i * 2) / 32768);
const FPS = 60, N = Math.ceil(pcm.length / hz * FPS), VENTANA = 2048, det = createVowelDetector();
const oido = Array.from({ length: N }, (_, n) => {
  const c = Math.round((n + 0.5) / FPS * hz) - VENTANA / 2, s = Float32Array.from({ length: VENTANA }, (_, i) => pcm[c + i] ?? 0);
  const db = 10 * Math.log10(s.subarray(512, 1536).reduce((a, x) => a + x * x, 0) / 1024 + 1e-12);
  return { nivel: Math.min(1, Math.max(0, (db + 45) / 33)), ...(({ vowel, confidence }) => ({ vocal: vowel, fe: confidence }))(det.analyze(s, hz)) };
});

// letras -> gestos: vocales, C = labios cerrados (m, p, b fuerte), R = labios casi juntos (b y v suaves)
function gestos(palabra) {
  const p = palabra.toLowerCase().normalize('NFD').replace(/[^a-z]/g, '').replace(/qu(?=[ei])/, 'q').replace(/gu(?=[ei])/, 'g').replace(/^y$/, 'i');
  return [...p].flatMap((l, i) => 'aeiou'.includes(l) ? [l] : 'mp'.includes(l) ? (p[i - 1] === 'm' ? [] : ['C']) : 'bv'.includes(l) ? ['R'] : []);
}
const CERCA = { ae: .4, ea: .4, ei: .5, ie: .5, ou: .6, uo: .6, ao: .3, oa: .3 };
const costo = (g, o) => g === 'C' ? 1.4 * o.nivel - .5 : g === 'R' ? .8 * o.nivel - .4 : -.7 * o.nivel - o.fe * (o.vocal === g ? 1 : CERCA[g + o.vocal] ?? 0);
// entre dos silabas con la misma forma, la consonante estrecha un instante la boca
const PASO = { o: 'u', e: 'i', a: 'a_media', a_media: 'i' };
const boca = Array(N).fill('cerrada'); let aciertos = 0, votos = 0;
for (const { texto, inicio, fin } of JSON.parse(fs.readFileSync(tiempos, 'utf8')).palabras) {
  const G = gestos(texto); let a = Math.round(inicio * FPS), z = Math.min(N, Math.round(fin * FPS));
  while (z - a > 4 && !oido[z - 1].nivel) z--; while (z - a > 4 && !oido[a].nivel) a++;   // el silencio pegado a la palabra no cuenta
  const T = z - a; if (!G.length) continue;
  const cortes = [];
  const min = g => Math.min(g === 'R' ? 3 : 4, Math.floor(T / G.length)), ideal = T / G.length;
  // reparto optimo de los fotogramas de la palabra entre sus gestos, en orden
  const D = [[0]], de = []; for (let k = 1; k <= G.length; k++) {
    D[k] = []; de[k] = []; for (let t = 1; t <= T; t++) { D[k][t] = Infinity; let suma = 0;
      for (let d = 1; d <= t; d++) { suma += costo(G[k - 1], oido[a + t - d]); const antes = D[k - 1][t - d];
        if (d >= min(G[k - 1]) && antes !== undefined) { const c = antes + suma + .012 * (d - ideal) ** 2; if (c < D[k][t]) { D[k][t] = c; de[k][t] = d; } } } }
  }
  for (let k = G.length, t = T; k; k--) { const d = de[k][t], g = G[k - 1], tramo = oido.slice(a + t - d, a + t), fuerza = Math.max(...tramo.map(o => o.nivel));
    const forma = { C: 'cerrada', R: 'i', a: fuerza > .85 && d > 5 ? 'a' : 'a_media', e: fuerza > .85 && d > 5 ? 'e' : 'a_media', i: 'i', o: fuerza > .5 ? 'o' : 'u', u: 'u' }[g];
    for (let i = a + t - d; i < a + t; i++) { boca[i] = forma; if ('aeiou'.includes(g) && oido[i].fe > .3) { votos++; aciertos += oido[i].vocal === g; } } t -= d; cortes.push(a + t); }
  for (const c of cortes) if (c && boca[c - 1] === boca[c] && PASO[boca[c]]) boca.fill(PASO[boca[c]], c - 1, c + 2);
}
// sin voz, boca cerrada
for (let n = 0; n < N; n++) if (!oido[n].nivel) boca[n] = 'cerrada';
// ningun gesto dura menos de 3 pasos (50 ms): evitaria leerse como un temblor
for (let n = 0, m; n < N; n = m) { for (m = n; m < N && boca[m] === boca[n]; m++); if (m - n < 3 && n) boca.fill(boca[n - 1], n, m); else if (m - n === 3 && boca[n] === 'cerrada') boca[m] = 'cerrada'; }   // un cierre de 3 podria caer entre dos fotogramas
fs.writeFileSync(salida, `// generado por labios.mjs; no editar\nimport { hablar } from './habla.mjs';\nexport const LABIOS = ${JSON.stringify(boca)};\nconst NIVEL = ${JSON.stringify(oido.map(o => +o.nivel.toFixed(2)))};\nexport const { FOTOGRAMAS, PARPADEOS, movimiento, ritmo } = hablar(LABIOS, NIVEL, ${pcm.length / hz});\n`);
const tramos = []; boca.forEach((f, n) => f === boca[n - 1] ? tramos.at(-1)[2]++ : tramos.push([f, n, 1]));
console.log('duracion', pcm.length / hz, 'pasos', N, '| el detector coincide con el texto en', Math.round(100 * aciertos / votos) + '% de', votos, 'pasos claros');
console.log(tramos.map(([f, n, d]) => `${(n / FPS).toFixed(2)} ${f}(${d})`).join('  '));
