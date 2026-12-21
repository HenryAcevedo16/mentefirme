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
// Cada toma: clip de origen, segundo en que empieza y velocidad; dur = frames que ocupa en el montaje.
// Los clips 2 y 3 repiten los últimos 10 s del anterior, por eso empiezan más adelante.
const TOMAS = [
  {clip: 1, desde: 3, vel: 1, dur: 333},
  // solo hasta que suelta la carta: aquí sigue atrapado en la mala noticia
  {clip: 3, desde: 6.97, vel: 0.95, dur: 126},
  // zoom: deja fuera del cuadro una lámpara moderna; se abre a medida que la cámara del clip la pierde
  {clip: 2, desde: 9.97, vel: 0.815, dur: 249, zoom: [1.15, 1.05]},
  {clip: 3, desde: 13.35, vel: 1, dur: 78},
  // "solo cambió de lugar" (26,4 s) cae sobre el camino
  {clip: 3, desde: 16.05, vel: 1, dur: 69},
];
export const TOTAL = TOMAS.reduce((n, t) => n + t.dur, 0);

// Tiempos (segundos) de cada frase en voz-epicteto3.mp3 (ver subtitulos.ts); se mantienen hasta justo antes de la siguiente.
const textos = [
  {t: 'LO QUE EPICTETO DESCUBRIÓ SOBRE LAS MALAS NOTICIAS', desde: 0, hasta: 3.4},
  {t: '"Debo ir al destierro…', desde: 19.3, hasta: 21.2},
  {t: '…¿y quién me impide ir sonriendo?" —\u00a0Epicteto', desde: 21.2, hasta: 23.55},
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

const Toma: React.FC<(typeof TOMAS)[number]> = ({clip, desde, vel, dur, zoom = [1, 1]}) => {
  const escala = interpolate(useCurrentFrame(), [0, dur], zoom);
  return (
    <OffthreadVideo
      src={staticFile(`epicteto${clip}.mp4`)}
      muted
      trimBefore={Math.round(desde * FPS)}
      playbackRate={vel}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        transform: `scale(${escala})`,
        transformOrigin: '50% 100%',
      }}
    />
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
    <Audio src={staticFile('voz-epicteto3.mp3')} />
  </AbsoluteFill>
);
