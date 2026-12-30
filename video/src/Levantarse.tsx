import {AbsoluteFill, Audio, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';

const FUNDIDO = 10;

// Cada clip nace del fotograma 190 del anterior: se corta ahí y el siguiente entra en su fotograma 1.
// P4 entra en el segundo 3, cuando ya lleva la capa abrochada (antes le cambia de golpe).
const CLIPS = [
  {id: 'P1', inicio: 0, desde: 0, dura: 191},
  {id: 'P2', inicio: 191, desde: 1, dura: 190},
  {id: 'P3', inicio: 381, desde: 1, dura: 191},
  {id: 'P4', inicio: 381 + 191 - FUNDIDO, desde: 72, dura: 120},
];

export const TOTAL_LEVANTARSE = 381 + 191 - FUNDIDO + 120;

const Clip: React.FC<{id: string; desde: number; fundido: boolean}> = ({id, desde, fundido}) => {
  const frame = useCurrentFrame();
  const opacity = fundido ? interpolate(frame, [0, FUNDIDO], [0, 1], {extrapolateRight: 'clamp'}) : 1;
  return (
    <AbsoluteFill style={{opacity}}>
      <OffthreadVideo muted src={staticFile(`marco-levantarse/${id}.mp4`)} trimBefore={desde} style={{width: '100%', height: '100%'}} />
    </AbsoluteFill>
  );
};

export const Levantarse: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: 'black'}}>
    <Audio src={staticFile('marco-levantarse/voz.mp3')} />
    {CLIPS.map((c) => (
      <Sequence key={c.id} name={c.id} from={c.inicio} durationInFrames={c.dura}>
        <Clip id={c.id} desde={c.desde} fundido={c.id === 'P4'} />
      </Sequence>
    ))}
  </AbsoluteFill>
);
