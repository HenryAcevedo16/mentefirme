import {AbsoluteFill, Audio, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {fijo, fontFamily, Subtitulos} from './Escena';

const FPS = 24;

// desde/dura: fotogramas de clips.mp4. sonido: [fotograma del tramo, volumen] del audio propio del clip.
export type Tramo = {id: string; inicio: number; desde: number; dura: number; sonido: number[][]};
// segundos de entrada y salida, texto
export type Frase = [number, number, string];

const Titulo: React.FC<{texto: string}> = ({texto}) => (
  <div
    style={{
      position: 'absolute',
      top: 250,
      left: 90,
      width: 900,
      fontFamily,
      fontWeight: 700,
      fontSize: 68,
      lineHeight: 1.15,
      letterSpacing: 2,
      textAlign: 'center',
      textWrap: 'balance',
      color: '#f3c969',
      textShadow: '0 3px 6px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.85)',
      opacity: interpolate(useCurrentFrame(), [64, 72], [1, 0], fijo),
    }}
  >
    {texto}
  </div>
);

export const Montaje: React.FC<{carpeta: string; titulo: string; volumenVoz: number; tramos: Tramo[]; frases: Frase[]}> = ({
  carpeta,
  titulo,
  volumenVoz,
  tramos,
  frases,
}) => (
  <AbsoluteFill style={{backgroundColor: 'black'}}>
    <Audio src={staticFile(`${carpeta}/voz.mp3`)} volume={volumenVoz} />
    {tramos.map((t) => (
      <Sequence key={t.id} name={t.id} from={t.inicio} durationInFrames={t.dura}>
        <OffthreadVideo
          src={staticFile(`${carpeta}/clips.mp4`)}
          trimBefore={t.desde}
          volume={(f) => interpolate(f, t.sonido.map((s) => s[0]), t.sonido.map((s) => s[1]), fijo)}
          style={{width: '100%', height: '100%'}}
        />
      </Sequence>
    ))}
    <Sequence name="Título" durationInFrames={72}>
      <Titulo texto={titulo} />
    </Sequence>
    <Subtitulos
      lista={frases.map(([desde, hasta, texto], i) => ({
        texto,
        desde: Math.round(desde * FPS),
        hasta: Math.round(Math.min(frases[i + 1]?.[0] ?? Infinity, hasta + 0.35) * FPS),
      }))}
      top={1380}
      tamano={80}
    />
  </AbsoluteFill>
);
