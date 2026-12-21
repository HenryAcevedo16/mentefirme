import {createTikTokStyleCaptions} from '@remotion/captions';
import {
  AbsoluteFill,
  Audio,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import {subtitulos} from './subtitulos';

const FPS = 30;
// Velocidad de toda la escena (1 = original). Los tiempos de abajo son siempre los de voz.mp3 sin ralentizar.
const VELOCIDAD = 0.9;
// clip1 = 15 s (450 frames), clip2 = 10 s (300 frames), a 30 fps y velocidad 1.
export const DURS = [450, 300].map((d) => Math.floor(d / VELOCIDAD));
export const TOTAL = DURS[0] + DURS[1];

// Tiempos (segundos) de cada frase en voz.mp3 (ver subtitulos.ts); se mantienen hasta justo antes de la siguiente.
const textos = [
  {t: '¿CUÁNTAS DE 10 PASARON DE VERDAD?', desde: 0, hasta: 3.45},
  {t: '"Sufrimos más en la imaginación que en la realidad." — Séneca', desde: 9.3, hasta: 11.95},
  {t: '¿Qué puedo hacer hoy?', desde: 14.51, hasta: 15.95},
  {t: 'No es un problema. Es solo un pensamiento.', desde: 18.1, hasta: 20.5},
  {t: 'Envíaselo a ese amigo que sufre por lo que aún no pasa', desde: 20.6, hasta: 23.25},
];

const Texto: React.FC<{t: string; dur: number}> = ({t, dur}) => {
  const f = useCurrentFrame();
  const opacity = interpolate(f, [0, 8, dur - 8, dur], [0, 1, 1, 0]);
  return (
    <AbsoluteFill
      style={{
        justifyContent: 'flex-end',
        alignItems: 'center',
        padding: '0 80px 340px',
        opacity,
      }}
    >
      <div
        style={{
          color: '#fff',
          fontFamily: 'Arial, sans-serif',
          fontWeight: 800,
          fontSize: 72,
          lineHeight: 1.15,
          textAlign: 'center',
          textShadow: '0 4px 24px rgba(0,0,0,0.8)',
        }}
      >
        {t}
      </div>
    </AbsoluteFill>
  );
};

// El texto grande tiene prioridad: se descartan las palabras que coinciden con él.
const {pages} = createTikTokStyleCaptions({
  captions: subtitulos.filter(
    (c) => !textos.some((t) => c.startMs < t.hasta * 1000 && c.endMs > t.desde * 1000),
  ),
  combineTokensWithinMilliseconds: 5000, // los cortes los marca pageBreakAfter
});

const Subtitulos: React.FC = () => {
  const ms = (useCurrentFrame() / FPS) * 1000 * VELOCIDAD;
  const page = pages.find(
    (p) =>
      ms >= p.startMs &&
      ms < Math.min(p.startMs + p.durationMs, p.tokens[p.tokens.length - 1].toMs + 300),
  );
  if (!page || textos.some((t) => ms >= t.desde * 1000 && ms < t.hasta * 1000)) {
    return null;
  }
  return (
    <AbsoluteFill
      style={{
        justifyContent: 'flex-end',
        alignItems: 'center',
        padding: '0 80px 340px',
      }}
    >
      <div
        style={{
          color: '#fff',
          fontFamily: 'Arial, sans-serif',
          fontWeight: 900,
          fontSize: 76,
          lineHeight: 1.15,
          textAlign: 'center',
          textTransform: 'uppercase',
          textWrap: 'balance',
          whiteSpace: 'pre-wrap',
          WebkitTextStroke: '14px #000',
          paintOrder: 'stroke',
        }}
      >
        {page.tokens.map((w, i) => {
          const sig = page.tokens[i + 1];
          const actual = (i === 0 || ms >= w.fromMs) && (!sig || ms < sig.fromMs);
          return (
            <span key={w.fromMs} style={actual ? {color: '#E1A82B'} : undefined}>
              {w.text}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const Video: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: '#000'}}>
    {DURS.map((d, i) => (
      <Sequence key={i} from={i === 0 ? 0 : DURS[0]} durationInFrames={d}>
        <OffthreadVideo
          src={staticFile(`clip${i + 1}.mp4`)}
          muted
          playbackRate={VELOCIDAD}
          style={{width: '100%', height: '100%', objectFit: 'cover'}}
        />
      </Sequence>
    ))}
    {textos.map(({t, desde, hasta}) => {
      const dur = Math.round(((hasta - desde) * FPS) / VELOCIDAD);
      return (
        <Sequence key={t} from={Math.round((desde * FPS) / VELOCIDAD)} durationInFrames={dur}>
          <Texto t={t} dur={dur} />
        </Sequence>
      );
    })}
    <Subtitulos />
    <Audio src={staticFile('voz.mp3')} playbackRate={VELOCIDAD} />
  </AbsoluteFill>
);
