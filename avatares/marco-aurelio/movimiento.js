// Movimiento calmado de Marco Aurelio: funcion pura del tiempo (s) -> parametros del avatar.
// Misma t, mismo resultado: sirve igual para la vista previa y para renderizar por fotogramas.
const suave = x => { const u = Math.min(1, Math.max(0, x)); return u * u * (3 - 2 * u); };
const azar = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };

export const RESPIRACION = 6;          // segundos por respiracion
export const PARPADEO = [4, 6];        // segundos entre parpadeos
const CERRAR = 0.13, CERRADO = 0.06, ABRIR = 0.21;

export function parpadeos(hasta) {
  const inicios = [];
  for (let t = 2.5, n = 0; t <= hasta; n++) { inicios.push(t); t += PARPADEO[0] + (PARPADEO[1] - PARPADEO[0]) * azar(n); }
  return inicios;
}

function ojo(t) {
  const x = t - (parpadeos(t).at(-1) ?? Infinity);
  if (x < 0 || x > CERRAR + CERRADO + ABRIR) return 1;
  if (x < CERRAR) return 1 - suave(x / CERRAR);
  if (x < CERRAR + CERRADO) return 0;
  return suave((x - CERRAR - CERRADO) / ABRIR);
}

function respirar(t) {
  const x = (t / RESPIRACION) % 1;
  if (x < 0.42) return suave(x / 0.42);
  if (x < 0.92) return 1 - suave((x - 0.42) / 0.5);
  return 0;
}

export function movimiento(t) {
  const o = (periodo, fase = 0) => Math.sin(t * 2 * Math.PI / periodo + fase) - Math.sin(fase);
  const ojos = ojo(t), aire = respirar(t);
  return {
    angleX: 4 * o(13) + 1.5 * o(7.3), angleY: 1.5 * o(11) + aire * 1.2, angleZ: 2 * o(17),
    bodyAngleX: 0, bodyAngleZ: 0, weightShift: 0,
    breath: aire * 0.75, eyeLOpen: ojos, eyeROpen: ojos, eyeSmile: 0, eyeSmileL: 0,
    gazeX: 0.12 * o(9), gazeY: 0, browY: 0, browAngle: 0,
    mouthOpen: 0, mouthForm: 0, blush: 0, armAngle: 0, handAngle: 0, fingerTap: 0,
  };
}
