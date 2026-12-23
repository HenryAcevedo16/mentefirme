import {createTikTokStyleCaptions} from '@remotion/captions';
import {
  AbsoluteFill,
  Audio,
  Freeze,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import {subtitulos} from './subtitulos';

const FPS = 30;
// Día 1 corto (Epicteto). Cada toma empieza en el frame que sigue a la anterior; `desde` = segundo del clip.
const TOMAS: {dur: number; desde: number; zoom?: number[]; fijo?: boolean; vel?: number}[] = [
  {desde: 5, vel: 0.75, dur: 128, zoom: [1, 1.08]}, // gancho: Epicteto de cerca, sin las manos de la multitud
  {desde: 10, dur: 259}, // cuerpo: el joven y su sombra
  {desde: 18.45, dur: 120, zoom: [1.15, 1.2]}, // puente
  {desde: 6, dur: 167, zoom: [1.2, 1.32], fijo: true}, // frase: rostro, imagen fija
  {desde: 23.9, dur: 211}, // loop y CTA
];
export const TOTAL = TOMAS.reduce((n, t) => n + t.dur, 0);

// Tiempos (segundos) en semana/dia1-corto.mp3 (ver subtitulos.ts).
const textos = [
  {t: 'CADA SÍ FINGIDO TE QUITA RESPETO', desde: 0, hasta: 4.27},
  {t: '"Si vives queriendo agradar a otros, has perdido tu rumbo." —\u00a0Epicteto', desde: 19.05, hasta: 22.4},
];

const Texto: React.FC<{t: string; dur: number}> = ({t, dur}) => {
  const f = useCurrentFrame();
  const opacity = interpolate(f, [0, 8, dur - 8, dur], [0, 1, 1, 0]);
  return (
    <AbsoluteFill
      style={{
        justifyContent: 'flex-end',
        alignItems: 'center',
        padding: '0 80px 440px',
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
          textWrap: 'balance',
          WebkitTextStroke: '14px #000',
          paintOrder: 'stroke',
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
        padding: '0 80px 440px',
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

const Toma: React.FC<(typeof TOMAS)[number]> = ({desde, dur, zoom = [1, 1.06], fijo, vel = 1}) => {
  const escala = interpolate(useCurrentFrame(), [0, dur], zoom);
  const video = (
    <OffthreadVideo
      src={staticFile('dia1-epicteto.mp4')}
      muted
      playbackRate={vel}
      trimBefore={Math.round(desde * FPS)}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        transform: `scale(${escala})`,
        transformOrigin: '50% 28%',
      }}
    />
  );
  return fijo ? <Freeze frame={0}>{video}</Freeze> : video;
};

export const Video: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: '#000'}}>
    {TOMAS.map((t, i) => (
      <Sequence
        key={i}
        from={TOMAS.slice(0, i).reduce((n, x) => n + x.dur, 0)}
        durationInFrames={t.dur}
      >
        <Toma {...t} />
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
    <Audio src={staticFile('semana/dia1-corto.mp3')} />
  </AbsoluteFill>
);
