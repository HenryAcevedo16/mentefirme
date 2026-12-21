import {createTikTokStyleCaptions} from '@remotion/captions';
import {
  AbsoluteFill,
  Img,
  Audio,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import {subtitulos} from './subtitulos';

const FPS = 30;
// El video dura 22 s y la voz 35: la imagen abre y cierra, y las tomas van algo más lentas.
// dur = frames en el montaje; sin `vel` es la imagen fija con zoom.
const TOMAS: {dur: number; desde?: number; vel?: number; zoom?: number[]}[] = [
  {dur: 134, zoom: [1, 1.1]},
  {desde: 0, vel: 0.98, dur: 290},
  {desde: 9.46, vel: 0.80, dur: 207},
  {desde: 15, vel: 0.99, dur: 213},
  {dur: 216, zoom: [1.12, 1.38]},
];
export const TOTAL = TOMAS.reduce((n, t) => n + t.dur, 0);

// Tiempos (segundos) de cada frase en voz-aristoteles-brian2.mp3 (ver subtitulos.ts); se mantienen hasta justo antes de la siguiente.
const textos = [
  {t: 'ARISTÓTELES Y LOS HÁBITOS', desde: 0, hasta: 4.1},
  {t: '"Somos lo que hacemos repetidamente.', desde: 23.4, hasta: 25.7},
  {t: 'La excelencia no es un acto, es un hábito." —\u00a0Aristóteles', desde: 25.7, hasta: 28.2},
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

const Toma: React.FC<(typeof TOMAS)[number]> = ({desde = 0, vel, dur, zoom = [1, 1]}) => {
  const escala = interpolate(useCurrentFrame(), [0, dur], zoom);
  const style: React.CSSProperties = {
    width: '100%',
    height: '100%',
    objectFit: 'cover',
    objectPosition: '50% 50%',
    transform: `scale(${escala})`,
    transformOrigin: '50% 30%',
  };
  return vel ? (
    <OffthreadVideo
      src={staticFile('aristoteles.mp4')}
      muted
      trimBefore={Math.round(desde * FPS)}
      playbackRate={vel}
      style={style}
    />
  ) : (
    <Img src={staticFile('aristoteles.jpg')} style={style} />
  );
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
    <Audio src={staticFile('voz-aristoteles-brian2.mp3')} />
  </AbsoluteFill>
);
