import './index.css';
import { Composition, Folder, Sequence } from 'remotion';
import { ALTO, ANCHO, FPS } from './marca';
import { ESCENAS, TOTAL } from './tiempos';
import { Video } from './Video';
import { VideoV1 } from './v1/Video';
import { VideoV2 } from './v2/Video';
import { VideoV3 } from './v3/Video';
import { E01Celular, E01_DUR, E01_FPS } from './serie/E01Celular';
import { QSCarreras, QS_DUR, QS_FPS } from './serie/QSCarreras';

// Cada escena como composición propia: es el mismo reel recortado a su tramo (banda, marca y subtítulos incluidos).
const Tramo: React.FC<{ desde: number; subtitulos: boolean }> = ({ desde, subtitulos }) => (
  <Sequence from={-desde}>
    <Video subtitulos={subtitulos} />
  </Sequence>
);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="STEM-siglas" component={Video} durationInFrames={TOTAL} fps={FPS} width={ANCHO} height={ALTO} defaultProps={{ subtitulos: true }} />
    <Folder name="escenas">
      {Object.entries(ESCENAS).map(([k, e], i) => (
        <Composition key={k} id={`${String(i + 1).padStart(2, '0')}-${k}`} component={Tramo} durationInFrames={e.dur} fps={FPS} width={ANCHO} height={ALTO} defaultProps={{ desde: e.from, subtitulos: true }} />
      ))}
    </Folder>
    <Folder name="serie">
      <Composition id="Serie-E01-celular-16x9" component={E01Celular} durationInFrames={E01_DUR} fps={E01_FPS} width={1920} height={1080} />
      <Composition id="Que-son-STEM-16x9" component={QSCarreras} durationInFrames={QS_DUR} fps={QS_FPS} width={1920} height={1080} />
    </Folder>
    <Folder name="versiones-anteriores">
      <Composition id="STEM-siglas-v1" component={VideoV1} durationInFrames={900} fps={FPS} width={ANCHO} height={ALTO} defaultProps={{ subtitulos: true }} />
      <Composition id="STEM-siglas-v2" component={VideoV2} durationInFrames={900} fps={FPS} width={ANCHO} height={ALTO} defaultProps={{ subtitulos: true }} />
      <Composition id="STEM-siglas-v3" component={VideoV3} durationInFrames={TOTAL} fps={FPS} width={ANCHO} height={ALTO} defaultProps={{ subtitulos: true }} />
    </Folder>
  </>
);
