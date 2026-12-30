import {Frase, Montaje, Tramo} from './Montaje';

// clips.mp4 es la exportación de Google Vids (30 fps) pasada a sus 24 reales: ffmpeg -vf decimate=cycle=5.
// P3 entra en "un rayo". sonido: [fotograma del tramo, volumen] del audio propio del clip;
// sube en la espada (P1, 60) y en el trueno (P3, 0), y queda bajo la voz en el resto.
const TRAMOS: Tramo[] = [
  {id: 'P1', inicio: 0, desde: 0, dura: 144, sonido: [[0, 0.15], [56, 0.15], [60, 0.6], [68, 0.6], [76, 0.15]]},
  {id: 'P2', inicio: 144, desde: 144, dura: 143, sonido: [[0, 0.25], [1, 0.25]]},
  {id: 'P3', inicio: 287, desde: 290, dura: 133, sonido: [[0, 0.5], [16, 0.5], [40, 0.2]]},
  {id: 'P4', inicio: 420, desde: 490, dura: 137, sonido: [[0, 0.35], [1, 0.35]]},
  {id: 'P5', inicio: 557, desde: 627, dura: 193, sonido: [[0, 0.25], [1, 0.25]]},
];

export const TOTAL_HERODES = 750;

// segundos de cada frase, según los tiempos por palabra de ElevenLabs
const FRASES: Frase[] = [
  [0, 1.04, 'Le gritó en la cara'],
  [1.12, 3.24, 'al hombre más poderoso de Roma.'],
  [3.44, 4.56, 'Y salió vivo.'],
  [4.8, 6.0, 'Lo acusó de injusto'],
  [6.12, 7.4, 'delante de todos.'],
  [7.68, 8.48, 'Marco Aurelio'],
  [8.64, 9.84, 'ni cambió la cara.'],
  [10.08, 11.92, 'El hombre no estaba en sí:'],
  [12.0, 13.44, 'un rayo acababa de matar'],
  [13.48, 14.56, 'a las dos muchachas'],
  [14.64, 15.96, 'que crió como hijas.'],
  [16.24, 17.12, 'Marco escribió:'],
  [17.6, 19.84, '"La bondad es invencible…'],
  [19.92, 20.88, 'si no es fingida."'],
  [21.44, 23.2, 'Tú conoces a alguien así:'],
  [23.28, 24.56, 'desde esa pérdida,'],
  [24.68, 25.72, 'todo le molesta.'],
  [26.0, 27.36, 'Tal vez la pregunta de hoy'],
  [27.44, 29.28, 'no es a quién le grita…'],
  [29.36, 31.04, 'sino por quién grita.'],
];

export const Herodes: React.FC = () => (
  <Montaje carpeta="marco-herodes" titulo="LE GRITÓ AL EMPERADOR" volumenVoz={1.7} tramos={TRAMOS} frases={FRASES} />
);
