import {AbsoluteFill, Audio, OffthreadVideo, Sequence, staticFile} from 'remotion';

// clips.mp4 es la exportación de Google Vids (30 fps) pasada a sus 24 reales: ffmpeg -vf decimate=cycle=5.
// Cada extensión repite los últimos 10 s de la anterior; se une 14 fotogramas antes del final, donde coinciden.
const TRAMOS = [
  {id: 'P1-P2', inicio: 0, desde: 0, dura: 371},
  {id: 'P3', inicio: 371, desde: 611, dura: 165},
  {id: 'P4', inicio: 536, desde: 1016, dura: 160},
];

export const TOTAL_CALLAR = 696;

export const Callar: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: 'black'}}>
    <Audio src={staticFile('seneca-callar/voz.mp3')} />
    {TRAMOS.map((t) => (
      <Sequence key={t.id} name={t.id} from={t.inicio} durationInFrames={t.dura}>
        <OffthreadVideo muted src={staticFile('seneca-callar/clips.mp4')} trimBefore={t.desde} style={{width: '100%', height: '100%'}} />
      </Sequence>
    ))}
  </AbsoluteFill>
);
