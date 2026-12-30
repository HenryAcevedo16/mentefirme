import {Frase, Montaje, Tramo} from './Montaje';

// clips.mp4 es la exportación de Google Vids (30 fps) pasada a sus 24 reales: ffmpeg -vf decimate=cycle=5.
// La ola golpea en P1 48; el pergamino brilla en "otra vida"; la tela se va en "se te hundió algo";
// en P5 mira a la cámara en "sino".
const TRAMOS: Tramo[] = [
  {id: 'P1', inicio: 0, desde: 0, dura: 137, sonido: [[0, 0.3], [40, 0.3], [48, 0.45], [62, 0.45], [80, 0.2]]},
  {id: 'P2', inicio: 137, desde: 192, dura: 144, sonido: [[0, 0.3], [90, 0.3], [115, 0.5]]},
  {id: 'P3', inicio: 281, desde: 425, dura: 130, sonido: [[0, 0.35], [1, 0.35]]},
  {id: 'P4', inicio: 411, desde: 629, dura: 68, sonido: [[0, 0.4], [1, 0.4]]},
  {id: 'P5', inicio: 479, desde: 780, dura: 176, sonido: [[0, 0.7], [1, 0.7]]},
];

export const TOTAL_ZENON = 655;

// segundos de cada frase, según los tiempos por palabra de ElevenLabs
const FRASES: Frase[] = [
  [0, 1.04, 'Su barco se hundió'],
  [1.16, 2.88, 'con todo lo que tenía…'],
  [2.96, 3.92, 'y años después'],
  [4.16, 5.48, 'dio las gracias.'],
  [5.92, 6.96, 'Zenón llegó a Atenas'],
  [7.12, 8.0, 'sin nada.'],
  [8.24, 9.56, 'Entró a una librería,'],
  [9.6, 11.52, 'y ahí empezó otra vida.'],
  [11.84, 13.28, 'Fundó el estoicismo.'],
  [13.36, 14.32, 'Y decía:'],
  [14.48, 15.52, '"Hice un buen viaje'],
  [15.6, 16.88, 'cuando naufragué."'],
  [17.12, 18.08, 'Quizá este año a ti'],
  [18.2, 19.92, 'también se te hundió algo.'],
  [20.0, 21.28, 'Tal vez la pregunta de hoy'],
  [21.36, 23.48, 'no es qué perdiste este año…'],
  [23.52, 24.8, 'sino qué no habrías'],
  [24.88, 26.32, 'encontrado sin perderlo.'],
];

export const Zenon: React.FC = () => (
  <Montaje carpeta="zenon" titulo="PERDIÓ TODO EN EL MAR" volumenVoz={1.5} tramos={TRAMOS} frases={FRASES} />
);
