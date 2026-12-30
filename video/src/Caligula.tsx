import {AbsoluteFill, Audio, OffthreadVideo, Sequence, staticFile} from 'remotion';

// clips.mp4 es la exportación de Google Vids (30 fps) pasada a sus 24 reales: ffmpeg -vf decimate=cycle=5.
// En P4 se borró la llama, que volvía a encenderse después del soplido.
// zoom de P2: saca de cuadro el brazalete de guardia que el generador le puso a Séneca.
const TRAMOS = [
  {id: 'P1', inicio: 0, desde: 0, dura: 132, zoom: 1},
  {id: 'P2', inicio: 132, desde: 193, dura: 156, zoom: 1.19},
  {id: 'P3', inicio: 288, desde: 386, dura: 192, zoom: 1},
  {id: 'P4', inicio: 480, desde: 590, dura: 168, zoom: 1},
];

export const TOTAL_CALIGULA = 648;

export const Caligula: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: 'black'}}>
    <Audio src={staticFile('seneca-caligula/voz.mp3')} />
    {TRAMOS.map((t) => (
      <Sequence key={t.id} name={t.id} from={t.inicio} durationInFrames={t.dura}>
        <OffthreadVideo
          muted
          src={staticFile('seneca-caligula/clips.mp4')}
          trimBefore={t.desde}
          style={{width: '100%', height: '100%', transform: `scale(${t.zoom})`, transformOrigin: '50% 0%'}}
        />
      </Sequence>
    ))}
  </AbsoluteFill>
);
