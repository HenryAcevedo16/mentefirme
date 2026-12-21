import {createTikTokStyleCaptions} from '@remotion/captions';
import {
  AbsoluteFill,
  Audio,
  Easing,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import {subtitulos} from './subtitulos';

const FPS = 30;
// Frames de cada clip que se usan (a 30 fps) y los que ocupan en el montaje.
// clip2 termina en 7,5 s, con el humo subiendo: después entra otro personaje.
// El corte cae justo antes de la cita, para que "Séneca decía" suene sobre su busto.
const CLIPS = [450, 225];
export const DURS = [575, 262];
export const TOTAL = DURS[0] + DURS[1];

// Tiempos (segundos) de cada frase en voz3.mp3 (ver subtitulos.ts); se mantienen hasta justo antes de la siguiente.
const textos = [
  {t: '¿CUÁNTAS PASARON DE VERDAD?', desde: 0, hasta: 4.55},
  {t: '"Sufrimos más en la imaginación…', desde: 19.3, hasta: 21.45},
  {t: '…que en la realidad." — Séneca', desde: 21.45, hasta: 23},
  {t: 'No es un problema. Es solo un pensamiento.', desde: 25.15, hasta: TOTAL / FPS},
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
  const ms = (useCurrentFrame() / FPS) * 1000;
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

const Clip: React.FC<{i: number}> = ({i}) => {
  // Zoom lento hacia el busto mientras clip1 panea hasta él.
  const escala = interpolate(useCurrentFrame(), [390, DURS[0]], [1, 1.14], {
    easing: Easing.inOut(Easing.sin),
    extrapolateLeft: 'clamp',
  });
  return (
    <OffthreadVideo
      src={staticFile(`clip${i + 1}.mp4`)}
      muted
      playbackRate={CLIPS[i] / DURS[i]}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        ...(i === 0 ? {transform: `scale(${escala})`, transformOrigin: '42% 30%'} : {}),
      }}
    />
  );
};

export const Video: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: '#000'}}>
    {DURS.map((d, i) => (
      <Sequence key={i} from={i === 0 ? 0 : DURS[0]} durationInFrames={d}>
        <Clip i={i} />
      </Sequence>
    ))}
    {textos.map(({t, desde, hasta}) => {
      const dur = Math.round((hasta - desde) * FPS);
      return (
        <Sequence key={t} from={Math.round(desde * FPS)} durationInFrames={dur}>
          <Texto t={t} dur={dur} />
        </Sequence>
      );
    })}
    <Subtitulos />
    <Audio src={staticFile('voz3.mp3')} />
  </AbsoluteFill>
);
