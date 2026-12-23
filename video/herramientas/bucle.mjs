// Movimiento de Marco Aurelio en un bucle exacto de 8 s: todo se repite con ese periodo.
export const DURACION = 8;
export const FOTOGRAMAS = 241;               // el ultimo no va en el video: comprueba que enlaza con el primero
export const PARPADEOS = [2.0, 6.3];          // separados 4,3 s y, al repetir el bucle, 3,7 s
const CERRAR = 0.13, CERRADO = 0.07, ABRIR = 0.2;
export const suave = x => { const u = Math.min(1, Math.max(0, x)); return u * u * (3 - 2 * u); };
const onda = (t, vueltas, fase = 0) => Math.sin(2 * Math.PI * (vueltas * t / DURACION + fase));

export function parpado(t, parpadeos) {
  const x = t - (parpadeos.findLast(p => p <= t) ?? Infinity);
  return x < 0 ? 1 : x < CERRAR ? 1 - suave(x / CERRAR) : x < CERRAR + CERRADO ? 0 : suave((x - CERRAR - CERRADO) / ABRIR);
}

export function movimiento(tiempo) {
  const t = (tiempo % DURACION + DURACION) % DURACION, ojos = parpado(t, PARPADEOS);
  const aire = (1 - Math.cos(2 * Math.PI * t / DURACION)) / 2;
  return {
    angleX: 3.2 * onda(t, 1, 0.1) + 0.8 * onda(t, 2, 0.35), angleY: 1.2 * aire + 0.8 * onda(t, 1, 0.6), angleZ: 1.4 * onda(t, 1, 0.8),
    bodyAngleX: 0, bodyAngleZ: 0, weightShift: 0,
    breath: 0.8 * aire, eyeLOpen: ojos, eyeROpen: ojos, eyeSmile: 0, eyeSmileL: 0,
    gazeX: 0.1 * onda(t, 1, 0.4), gazeY: 0, browY: 0, browAngle: 0,
    mouthOpen: 0, mouthForm: 0, blush: 0, armAngle: 0, handAngle: 0, fingerTap: 0,
  };
}
