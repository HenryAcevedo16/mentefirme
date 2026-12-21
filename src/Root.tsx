import {Composition} from 'remotion';
import {Video, TOTAL} from './Video';

export const Root: React.FC = () => (
  <Composition
    id="MenteFirme"
    component={Video}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={TOTAL}
  />
);
