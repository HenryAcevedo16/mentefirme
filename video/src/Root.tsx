import {Composition} from 'remotion';
import vozEscena1 from '../../voz-escena1.json';
import vozFamilia from '../../voz-familia.json';
import vozNochebuena from '../../voz-nochebuena.json';
import vozTiempo from '../../voz-tiempo.json';
import {duracion, Escena} from './Escena';
import {Levantarse, TOTAL_LEVANTARSE} from './Levantarse';
import {Callar, TOTAL_CALLAR} from './Callar';
import {Caligula, TOTAL_CALIGULA} from './Caligula';
import {Herodes, TOTAL_HERODES} from './Herodes';
import {Zenon, TOTAL_ZENON} from './Zenon';
import familia from './familia.json';
import nochebuena from './nochebuena.json';
import tiempo from './tiempo.json';

const ESCENAS = {
  Escena1: {
    ambiente: 'estudio' as const,
    video: 'marco-habla.webm',
    audio: 'voz-escena1.mp3',
    segundos: 9.378,
    voz: vozEscena1,
    bloques: ['¿Cuántas veces al día|te enojas por algo|que no controlas?|Yo goberné un imperio...|y aun así,|solo pude gobernarme|a mí mismo.'],
  },
  Nochebuena: {
    ambiente: 'estudio' as const,
    video: 'marco-nochebuena.webm',
    audio: 'voz-nochebuena.mp3',
    segundos: 47.699,
    voz: vozNochebuena,
    bloques: nochebuena.bloques,
  },
  Familia: {
    ambiente: 'estudio' as const,
    video: 'marco-familia.webm',
    audio: 'voz-familia.mp3',
    segundos: 47.412,
    voz: vozFamilia,
    bloques: familia.bloques,
  },
  Tiempo: {
    ambiente: 'biblioteca' as const,
    video: 'seneca-tiempo.webm',
    audio: 'voz-tiempo.mp3',
    segundos: 47.804,
    voz: vozTiempo,
    bloques: tiempo.bloques,
  },
};

export const Root: React.FC = () => (
  <>
    {Object.entries(ESCENAS).map(([id, props]) => (
      <Composition key={id} id={id} component={Escena} defaultProps={props} width={1080} height={1920} fps={30} durationInFrames={duracion(props)} />
    ))}
    <Composition id="Levantarse" component={Levantarse} width={1080} height={1920} fps={24} durationInFrames={TOTAL_LEVANTARSE} />
    <Composition id="Callar" component={Callar} width={1080} height={1920} fps={24} durationInFrames={TOTAL_CALLAR} />
    <Composition id="Caligula" component={Caligula} width={1080} height={1920} fps={24} durationInFrames={TOTAL_CALIGULA} />
    <Composition id="Herodes" component={Herodes} width={1080} height={1920} fps={24} durationInFrames={TOTAL_HERODES} />
    <Composition id="Zenon" component={Zenon} width={1080} height={1920} fps={24} durationInFrames={TOTAL_ZENON} />
  </>
);
