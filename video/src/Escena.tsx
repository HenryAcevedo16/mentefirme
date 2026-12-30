import {loadFont} from '@remotion/google-fonts/Lora';
import {
  AbsoluteFill,
  Audio,
  Easing,
  Freeze,
  Img,
  interpolate,
  OffthreadVideo,
  random,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

export const {fontFamily} = loadFont('normal', {weights: ['700'], subsets: ['latin']});

const AMBIENTES = {
  estudio: {imagen: 'fondo-estudio.jpg', encuadre: 'translate(-190px, -576px) scale(1.3)', llama: {x: 189, y: 910}, sombra: false},
  // la toga de Seneca es clara: una sombra suave detras del texto mantiene legible el blanco
  biblioteca: {imagen: 'fondo-biblioteca.jpg', encuadre: 'none', llama: {x: 319, y: 958}, sombra: true},
};
type Ambiente = (typeof AMBIENTES)[keyof typeof AMBIENTES];
const FPS = 30;

type Props = {
  ambiente: keyof typeof AMBIENTES;
  video: string; // fondo transparente, en public/
  audio: string;
  segundos: number; // lo que dura el audio
  voz: {palabras: {inicio: number; fin: number}[]};
  bloques: string[]; // | separa subtitulos; cada bloque cambia el plano
};
export const duracion = ({segundos}: Props) => Math.ceil((segundos + 0.5) * FPS);

const subtitular = ({voz, bloques}: Props) => {
  let a = 0;
  const subtitulos = bloques.flatMap((bloque, plano) =>
    bloque.split('|').map((texto) => {
      const primera = voz.palabras[a];
      const ultima = voz.palabras[(a += texto.split(' ').length) - 1];
      const siguiente = voz.palabras[a]?.inicio ?? Infinity;
      return {texto, plano, desde: Math.round(primera.inicio * FPS), hasta: Math.round(Math.min(siguiente, ultima.fin + 0.35) * FPS)};
    }),
  );
  if (a !== voz.palabras.length) throw new Error(`el guion tiene ${a} palabras y la voz ${voz.palabras.length}`);
  return subtitulos;
};
export const fijo = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const useZoom = (hasta: number) => {
  const {durationInFrames} = useVideoConfig();
  return interpolate(useCurrentFrame(), [0, durationInFrames - 1], [1, hasta], fijo);
};

const Fondo: React.FC<Ambiente> = ({imagen, encuadre, llama}) => (
  <AbsoluteFill style={{scale: String(useZoom(1.04)), transformOrigin: `${llama.x}px ${llama.y}px`}}>
    <AbsoluteFill style={{filter: 'blur(2px)'}}>
      <Img
        src={staticFile(imagen)}
        style={{width: 1080, height: 1920, transformOrigin: '0 0', transform: encuadre}}
      />
    </AbsoluteFill>
  </AbsoluteFill>
);

const LuzLampara: React.FC<Ambiente> = ({llama}) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  // tres ondas de ritmos distintos: parpadeo irregular pero suave
  const parpadeo = 0.5 * Math.sin(t * 5.1) + 0.3 * Math.sin(t * 8.7 + 1) + 0.2 * Math.sin(t * 13.3 + 2);
  return (
    <AbsoluteFill
      style={{
        mixBlendMode: 'screen',
        opacity: 0.8 + 0.2 * parpadeo,
        scale: String(1 + 0.03 * parpadeo),
        transformOrigin: `${llama.x}px ${llama.y}px`,
        background: `radial-gradient(circle 560px at ${llama.x}px ${llama.y}px, rgba(255,176,84,0.42), rgba(255,140,50,0.17) 35%, rgba(255,120,30,0.05) 68%, transparent)`,
      }}
    />
  );
};

// Tono medido en prueba-escena1.jpg: cada canal se multiplica por estos valores a cada lado.
const TONO = {izquierda: [0.9, 0.77, 0.62], derecha: [0.56, 0.58, 0.65]};

const Personaje: React.FC<{lado: keyof typeof TONO; video: string; segundos: number}> = ({lado, video, segundos}) => {
  const fotogramas = Math.ceil(segundos * FPS);
  const [r, g, b] = TONO[lado];
  return (
    <AbsoluteFill style={lado === 'izquierda' ? {maskImage: 'linear-gradient(to right, black, transparent)'} : undefined}>
      <svg width="0" height="0" style={{position: 'absolute'}}>
        <filter id={`tono-${lado}`} colorInterpolationFilters="sRGB">
          <feColorMatrix values={`${r} 0 0 0 0  0 ${g} 0 0 0  0 0 ${b} 0 0  0 0 0 1 0`} />
        </filter>
      </svg>
      {/* al acabar la voz se sostiene la ultima imagen */}
      <Freeze frame={fotogramas - 1} active={(f) => f >= fotogramas}>
        <OffthreadVideo
          src={staticFile(video)}
          transparent
          muted
          style={{position: 'absolute', top: 150, width: 1080, height: 1920, filter: `url(#tono-${lado})`}}
        />
      </Freeze>
    </AbsoluteFill>
  );
};

const Polvo: React.FC = () => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  return (
    <AbsoluteFill>
      {Array.from({length: 40}, (_, i) => {
        const azar = (que: string) => random(`polvo-${que}-${i}`);
        const lado = 3 + azar('lado') * 5;
        const y = (((azar('y') * 1960 - t * (18 + azar('vel') * 34)) % 1960) + 1960) % 1960;
        const x = azar('x') * 1080 + Math.sin(t * (0.4 + azar('ritmo') * 0.6) + azar('fase') * 6.28) * 16;
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: x,
              top: y - 20,
              width: lado,
              height: lado,
              borderRadius: '50%',
              backgroundColor: '#ffd27a',
              boxShadow: `0 0 ${lado * 2}px rgba(255,190,90,0.8)`,
              // se apaga al llegar a los bordes para que no aparezca de golpe
              opacity:
                (0.3 + azar('brillo') * 0.45) *
                (0.75 + 0.25 * Math.sin(t * 1.8 + azar('fase') * 6.28)) *
                interpolate(y, [0, 120, 1840, 1960], [0, 1, 1, 0]),
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

const Vineta: React.FC = () => (
  <AbsoluteFill style={{background: 'radial-gradient(ellipse 78% 70% at 50% 47%, transparent 58%, rgba(4,5,14,0.55) 130%)'}} />
);

type Subtitulo = {texto: string; desde: number; hasta: number};
export const Subtitulos: React.FC<{lista: Subtitulo[]; top?: number; tamano?: number}> = ({lista, top = 1250, tamano = 96}) => {
  const frame = useCurrentFrame();
  const actual = lista.find((s) => frame >= s.desde && frame < s.hasta);
  if (!actual) return null;
  const entrada = interpolate(frame, [actual.desde - 1, actual.desde + 4], [0, 1], {...fijo, easing: Easing.out(Easing.cubic)});
  return (
    <div
      style={{
        position: 'absolute',
        top,
        left: 90,
        width: 900,
        height: 300,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <div
        style={{
          fontFamily,
          fontWeight: 700,
          fontSize: tamano,
          lineHeight: 1.18,
          color: 'white',
          textAlign: 'center',
          textWrap: 'balance',
          textShadow: '0 3px 6px rgba(0,0,0,0.9), 0 0 22px rgba(0,0,0,0.85), 0 0 48px rgba(0,0,0,0.75), 0 0 90px rgba(0,0,0,0.6)',
          opacity: entrada,
          translate: `0 ${(1 - entrada) * 14}px`,
        }}
      >
        {actual.texto}
      </div>
    </div>
  );
};

export const Escena: React.FC<Props> = (props) => {
  const frame = useCurrentFrame();
  const {video, audio, segundos} = props;
  const ambiente = AMBIENTES[props.ambiente];
  const subtitulos = subtitular(props);
  // plano abierto y plano algo mas cerca, alternos; la llama queda siempre dentro
  const plano = subtitulos.findLast((s) => frame >= s.desde)?.plano ?? 0;
  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      <AbsoluteFill style={{scale: plano % 2 ? '1.13' : '1', transformOrigin: '420px 900px'}}>
        <Fondo {...ambiente} />
        <LuzLampara {...ambiente} />
        <AbsoluteFill style={{scale: String(useZoom(1.06)), transformOrigin: '50% 100%'}}>
          <Personaje lado="derecha" video={video} segundos={segundos} />
          <Personaje lado="izquierda" video={video} segundos={segundos} />
        </AbsoluteFill>
        <Polvo />
      </AbsoluteFill>
      <Vineta />
      {ambiente.sombra && (
        <AbsoluteFill style={{background: 'linear-gradient(transparent 1120px, rgba(10,8,14,0.5) 1290px, rgba(10,8,14,0.5) 1510px, transparent 1720px)'}} />
      )}
      <Subtitulos lista={subtitulos} />
      {/* al pasar de mono a estereo se pierden 3 dB */}
      <Audio src={staticFile(audio)} volume={Math.SQRT2} />
    </AbsoluteFill>
  );
};
