// Marco Aurelio hablando: el cuerpo es el de bucle.mjs; la boca sale de la voz (labios.mjs), a 60 pasos por segundo.
import { movimiento as cuerpo, parpado, suave } from './bucle.mjs';

export function hablar(labios, NIVEL, DURACION) {
  const FOTOGRAMAS = Math.ceil(DURACION * 30);
  const FRENO = FOTOGRAMAS / 30 - 1;            // en el ultimo segundo el cuerpo se detiene: la escena sostiene la imagen final
  const ritmo = t => Math.max(0.02, 1 - suave(t - FRENO));
  const reloj = t => { const u = Math.max(0, t - FRENO); return t - u + u - u ** 3 + u ** 4 / 2; };

  const ABERTURA = { cerrada: 0, i: 0.45, e: 0.55, a_media: 0.48, a: 0.78, o: 0.62, u: 0.52 };
  const FORMA = { i: -0.9, e: -0.4, a_media: 0, a: 0, o: 0.5, u: 0.95 };
  // suavizado simetrico: no retrasa la boca respecto a la voz
  const suavizar = (v, s) => v.map((_, n) => { let a = 0, p = 0; for (let k = -Math.ceil(3 * s); k <= 3 * s; k++) { const w = Math.exp(-k * k / (2 * s * s)); a += w * (v[n + k] ?? 0); p += w; } return a / p; });
  const abertura = suavizar(labios.map(f => ABERTURA[f]), 1.1), enfasis = suavizar(NIVEL, 9);
  // con la boca cerrada manda la forma abierta mas cercana, para que se cierre y se abra sin cambiar de dibujo
  const forma = labios.map((f, n) => { for (let d = 0; ; d++) { const c = [labios[n - d], labios[n + d]].find(x => x in FORMA); if (c) return FORMA[c]; } });

  // un parpadeo cada 4 a 6 s, en una pausa de la voz si la hay
  const PARPADEOS = [1.3];
  for (let t; (t = PARPADEOS.at(-1)) + 7 < DURACION;) {
    const pausa = labios.findIndex((f, n) => n > (t + 4) * 60 && n < (t + 6) * 60 && labios.slice(n - 4, n + 16).every(x => x === 'cerrada'));
    PARPADEOS.push(pausa < 0 ? t + 4.9 : pausa / 60);
  }

  function movimiento(t) {
    const P = cuerpo(reloj(t)), n = Math.round(t * 60) + 1, ojos = parpado(t, PARPADEOS);   // +1: mitad del fotograma
    return { ...P, angleY: P.angleY - 1.2 * (enfasis[n] ?? 0), eyeLOpen: ojos, eyeROpen: ojos, mouthOpen: abertura[n] ?? 0, mouthForm: forma[n] ?? 0 };
  }
  return { FOTOGRAMAS, PARPADEOS, movimiento, ritmo };
}
