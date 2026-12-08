import { Fragment } from 'react';
// «¿Qué son las carreras STEM?» — video explicativo 16:9, 1920×1080, ≈ 52 s.
// Fondo: toma continua de Seedance 2.5 con speed ramp (public/serie/qs_rampa.mp4, herramientas/rampa.py).
// Encima: titulares sincronizados palabra por palabra con la locución aprobada, botones S·T·E·M y cierre con el logo «Aceleradores STEM» y las instituciones.
import { AbsoluteFill, Audio, Img, OffthreadVideo, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { Titular } from '../componentes/collage';
import { FONT, SCRIPT } from '../fonts';
import { C, SCRIPT_ROT, rampa, salida, suave } from '../marca';
import { BOTON, BloqueSigla, HUECO, posBoton } from './BloqueSigla';
import { AREAS, AVISO_IA, HASHTAGS, PREGUNTA, TITULAR } from './contenido';
import { QS_ACCIONES, QS_CARRERAS, QS_EJEMPLOS, QS_EJEMPLO_AREA, QS_IGUAL, QS_LETRAS, QS_MUNDO, QS_ROBOT, QS_SUBTITULO, QS_SUMANDOS, QS_TITULO } from './qs_contenido';
import { LOGO_STEM, LOGO_STEM_VIEWBOX } from './logo_stem';
import T from './qs_tiempos.json';

export const QS_FPS = T.fps;
export const QS_DUR = Math.round(T.duracion * T.fps);
const W = 1920;
const H = 1080;
const MX = 110;
const fr = (s: number) => Math.round(s * T.fps);
const EV = T.eventos;

/** Fotograma en que se dice `texto` (primera vez a partir del segundo `desde`). */
const palabra = (texto: string, desde = 0) => {
  const p = (T.palabras as [string, number, string][]).find(([t, s]) => t === texto && s >= desde - 0.01);
  if (!p) throw new Error(`palabra no encontrada: ${texto}`);
  return fr(p[1]);
};

const BLOQUE = { left: MX, top: H - 110 - (BOTON * 2 + HUECO) };
// cada letra se enciende con su «S,», «T,», «E,», «M,» y su ficha se va justo antes de la siguiente
const LLEGADAS = ['S,', 'T,', 'E,', 'M,'].map((l) => palabra(l));
const SALIDAS = [...LLEGADAS.slice(1), fr(EV.mundo)].map((x) => x - 6);

// botones S·T·E·M con los colores del logo, en el mismo orden que los cubos de la apertura
const COLORES_STEM = [
  { fondo: '#2888D2', letra: '#FFFFFF' },
  { fondo: '#7DB9E8', letra: '#1C3567' },
  { fondo: '#FADCBC', letra: '#1C3567' },
  { fondo: '#D91328', letra: '#FFFFFF' },
];

// fotograma del corte seco entre los tramos 6 y 7 (fuente 34,36 s según la rampa de qs_tiempos.json)
const CORTE_ROBOT = 1277;

const vida = (f: number, a: number, b: number, dentro = 8, fuera = 7) => rampa(f, a, a + dentro, salida) * (1 - rampa(f, b - fuera, b, suave));

/** Titular de varias líneas; la palabra clave va en el acento. Cada línea entra con su primera palabra. */
const Bloque: React.FC<{ lineas: string[]; clave: string; entradas: number[]; tam: number; fin: number; top?: number }> = ({ lineas, clave, entradas, tam, fin, top = 112 }) => {
  const f = useCurrentFrame();
  const v = vida(f, entradas[0], fin, 1, 8);
  if (v <= 0) return null;
  return (
    <div style={{ position: 'absolute', left: MX, top, opacity: v }}>
      {lineas.map((l, i) => (
        <Titular key={l} entra={entradas[i]} dur={12}>
          <span style={{ fontWeight: 900, fontSize: tam, lineHeight: 1.04, letterSpacing: -2.5, color: C.blanco }}>
            {l.split(' ').map((p, k) => (
              <span key={k} style={{ color: p === clave ? C.acento : C.blanco }}>
                {k ? ' ' : ''}
                {p}
              </span>
            ))}
          </span>
        </Titular>
      ))}
    </div>
  );
};

/** Píldora de vidrio con texto (carreras, acciones, sumandos). */
const Pildora: React.FC<{ texto: string; entra: number; fuerte?: boolean; tam?: number }> = ({ texto, entra, fuerte = false, tam = 32 }) => {
  const f = useCurrentFrame();
  const t = rampa(f, entra, entra + 12, salida);
  return (
    <div
      style={{
        display: 'inline-block',
        padding: `${tam * 0.36}px ${tam * 0.72}px`,
        borderRadius: 999,
        background: fuerte ? C.acento : 'rgba(255,255,255,0.14)',
        border: fuerte ? 'none' : '2px solid rgba(255,255,255,0.55)',
        backdropFilter: 'blur(8px)',
        color: C.blanco,
        fontWeight: 800,
        fontSize: tam,
        whiteSpace: 'nowrap',
        opacity: t,
        scale: String(0.8 + 0.2 * t),
        transformOrigin: '0% 50%',
        boxShadow: '0 12px 30px rgba(4,10,34,0.35)',
      }}
    >
      {texto}
    </div>
  );
};

// ───────── Apertura: «¿Qué son las carreras STEM?» + «Son cuatro áreas…» ─────────
const Apertura: React.FC = () => {
  const f = useCurrentFrame();
  const fin = palabra('Cuatro') - 2;
  const sub = palabra('Son');
  const ts = rampa(f, sub, sub + 14, salida);
  return (
    <>
      <Bloque lineas={QS_TITULO.lineas} clave={QS_TITULO.clave} entradas={[palabra('¿Qué'), palabra('carreras')]} tam={104} fin={fin} />
      <div style={{ position: 'absolute', left: MX, top: 362, fontWeight: 700, fontSize: 46, lineHeight: 1.2, maxWidth: 600, color: C.suave, opacity: ts * (1 - rampa(f, fin - 8, fin)), translate: `0px ${(1 - ts) * 24}px` }}>{QS_SUBTITULO}</div>
    </>
  );
};

// ───────── Ficha de cada área: letra · inglés, nombre en español y sus carreras ─────────
const Ficha: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  const a = AREAS[i];
  const ini = LLEGADAS[i];
  const v = vida(f, ini, SALIDAS[i], 6, 6);
  if (v <= 0) return null;
  const clave = palabra(a.espanol.toLowerCase(), ini / T.fps);
  return (
    <div style={{ position: 'absolute', left: MX, top: 112, opacity: v, translate: `${(1 - v) * -40}px 0px` }}>
      <Titular entra={ini} dur={10}>
        <span style={{ fontWeight: 800, fontSize: 34, letterSpacing: 6, color: C.acento }}>
          {a.letra} · {a.ingles.toUpperCase()}
        </span>
      </Titular>
      <div style={{ height: 6 }} />
      <Titular entra={clave - 3} dur={12}>
        <span style={{ fontWeight: 900, fontSize: 124, lineHeight: 1, letterSpacing: -3, color: C.blanco }}>{a.espanol}</span>
      </Titular>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 14, marginTop: 30, width: 760 }}>
        {QS_CARRERAS[i].map((c, k) => (
          <Pildora key={c} texto={c} entra={clave + 4 + k * 4} />
        ))}
      </div>
    </div>
  );
};

// ───────── «Estudian cómo funciona el mundo» + investigar / crear herramientas / resolver problemas ─────────
const Mundo: React.FC = () => {
  const desde = EV.mundo;
  const fin = palabra('Algunos') - 2;
  const f = useCurrentFrame();
  const v = vida(f, palabra('Estudian'), fin, 1, 8);
  return (
    <>
      <Bloque lineas={QS_MUNDO.lineas} clave={QS_MUNDO.clave} entradas={[palabra('Estudian'), palabra('funciona', desde)]} tam={88} fin={fin} />
      {/* a la derecha de los botones: el titular ocupa la parte de arriba */}
      <div style={{ position: 'absolute', left: BLOQUE.left + BOTON * 2 + HUECO + 40, top: BLOQUE.top + 36, display: 'flex', flexDirection: 'column', gap: 18, alignItems: 'flex-start', opacity: v }}>
        {QS_ACCIONES.map((a, k) => (
          <Pildora key={a.texto} texto={a.texto} entra={palabra(a.palabra, desde) - 3} fuerte={k === 1} tam={40} />
        ))}
      </div>
    </>
  );
};

// ───────── Ejemplos: una carrera junto al botón de su área, cuando se dice ─────────
const Ejemplos: React.FC = () => {
  const f = useCurrentFrame();
  const desde = palabra('Algunos') / T.fps;
  const fin = palabra('Cada') - 2;
  const v = vida(f, palabra('Algunos'), fin, 1, 8);
  if (v <= 0) return null;
  return (
    <>
      <Bloque lineas={QS_EJEMPLOS.lineas} clave={QS_EJEMPLOS.clave} entradas={[palabra('Algunos'), palabra('de', desde)]} tam={88} fin={fin} />
      {QS_EJEMPLO_AREA.map((e, i) => {
        const b = posBoton(i);
        // las dos columnas: la izquierda (S, E) deja su etiqueta encima del botón de la derecha → se apila a la derecha del bloque
        const x = BLOQUE.left + BOTON * 2 + HUECO + 34;
        const y = BLOQUE.top + b.y + (i % 2) * 96 + 30;
        return (
          <div key={e.texto} style={{ position: 'absolute', left: x, top: y, opacity: v, display: 'flex', alignItems: 'center', gap: 14 }}>
            <span style={{ fontWeight: 900, fontSize: 34, color: C.acento, width: 30 }}>{AREAS[i].letra}</span>
            <Pildora texto={e.texto} entra={palabra(e.palabra, desde) - 3} tam={36} />
          </div>
        );
      })}
    </>
  );
};

// ───────── «Cada área tiene sus propias carreras, pero muchas trabajan juntas.» ─────────
const Juntas: React.FC = () => {
  const desde = palabra('Cada') / T.fps;
  return (
    <Bloque
      lineas={TITULAR.lineas}
      clave={TITULAR.clave}
      entradas={[palabra('Cada'), palabra('sus', desde), palabra('pero', desde), palabra('juntas', desde) - 3]}
      tam={80}
      fin={palabra('Para') - 2}
    />
  );
};

// ───────── Programación + Ingeniería + Matemáticas = un robot ─────────
const Robot: React.FC = () => {
  const f = useCurrentFrame();
  const desde = palabra('Para') / T.fps;
  const fin = fr(EV.pregunta) - 1;
  const v = vida(f, palabra('Para'), fin, 1, 8);
  const igual = palabra('matemáticas', desde) + 16; // justo al terminar la frase
  const ti = rampa(f, igual, igual + 12, salida);
  if (v <= 0) return null;
  return (
    <>
      <Bloque lineas={QS_ROBOT.lineas} clave={QS_ROBOT.clave} entradas={[palabra('Para'), palabra('un', desde)]} tam={96} fin={fin} />
      <div style={{ position: 'absolute', left: MX, top: 356, opacity: v, display: 'flex', flexDirection: 'column', gap: 16, alignItems: 'flex-start' }}>
        {QS_SUMANDOS.map((s, k) => (
          <div key={s.texto} style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <span style={{ fontWeight: 900, fontSize: 44, color: C.cian, width: 34, opacity: k ? rampa(f, palabra(s.palabra, desde) - 3, palabra(s.palabra, desde) + 6) : 0 }}>+</span>
            <span style={{ fontWeight: 900, fontSize: 30, color: C.acento, width: 26, opacity: rampa(f, palabra(s.palabra, desde) - 3, palabra(s.palabra, desde) + 6) }}>{AREAS[s.area].letra}</span>
            <Pildora texto={s.texto} entra={palabra(s.palabra, desde) - 3} tam={40} />
          </div>
        ))}
        <div style={{ marginTop: 10, fontWeight: 900, fontSize: 92, letterSpacing: -2, color: C.acento, opacity: ti, scale: String(0.85 + 0.15 * ti), transformOrigin: '0% 50%', textShadow: '0 8px 30px rgba(4,10,34,0.45)' }}>
          {QS_IGUAL}
        </div>
      </div>
    </>
  );
};

// ───────── ¿Qué área te da más curiosidad? ─────────
const Pregunta: React.FC = () => {
  const f = useCurrentFrame();
  const ini = fr(EV.pregunta);
  const v = vida(f, ini, fr(EV.cierre) + 10, 1, 1);
  if (v <= 0) return null;
  const k = palabra('curiosidad?') - 3;
  const c = rampa(f, k, k + 12, salida);
  return (
    <div style={{ position: 'absolute', left: MX, top: 170, opacity: v }}>
      {/* en dos líneas: el robot en primer plano ocupa el centro del cuadro */}
      <Titular entra={ini} dur={12}>
        <span style={{ fontWeight: 900, fontSize: 84, letterSpacing: -2, color: C.blanco }}>{PREGUNTA.antes.split(' ').slice(0, -1).join(' ')}</span>
      </Titular>
      <div style={{ marginTop: -18, display: 'flex', alignItems: 'baseline', gap: 18 }}>
        <span style={{ fontWeight: 900, fontSize: 84, letterSpacing: -2, color: C.blanco }}>{PREGUNTA.antes.split(' ').slice(-1)[0]}</span>
        <span style={{ fontFamily: SCRIPT, fontWeight: 700, fontSize: 136, lineHeight: 1, color: C.acento, rotate: `${SCRIPT_ROT}deg`, display: 'inline-block', opacity: c, scale: String(0.85 + 0.15 * c), transformOrigin: '0% 70%' }}>
          {PREGUNTA.clave}
        </span>
        <span style={{ fontWeight: 900, fontSize: 96, color: C.blanco, opacity: c, marginLeft: -12 }}>{PREGUNTA.despues}</span>
      </div>
    </div>
  );
};

// ───────── Cierre: primero se arma el logo «Aceleradores STEM», luego entran debajo los logos de las instituciones ─────────
// aspecto = ancho/alto del PNG (public/logos, ver herramientas/logos_cierre.py). Todos ocupan más o menos la misma área.
const LOGOS = [
  { archivo: 'mescyt.png', aspecto: 1531 / 600 },
  { archivo: 'educacion.png', aspecto: 770 / 600 },
  { archivo: 'micm.png', aspecto: 760 / 600 },
  { archivo: 'labpp.png', aspecto: 451 / 600 },
  { archivo: 'minpre.png', aspecto: 640 / 600 },
];
const LOGO_K = 168;
// los cuatro rombos llegan desde fuera (como los cubos de la apertura), girando, y encajan en el sello
const ROMBOS = [
  { p: LOGO_STEM.rombo_azul, cx: 551.94, cy: 496.7, dx: 160, dy: -40 },
  { p: LOGO_STEM.rombo_rojo, cx: 518, cy: 462.7, dx: 40, dy: -170 },
  { p: LOGO_STEM.rombo_crema, cx: 484.06, cy: 496.7, dx: -170, dy: -30 },
  { p: LOGO_STEM.rombo_marino, cx: 518, cy: 530.6, dx: -30, dy: 150 },
];
const LogoStem: React.FC<{ ini: number; alto: number }> = ({ ini, alto }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const [vx, vy, vw, vh] = LOGO_STEM_VIEWBOX.split(' ').map(Number);
  const texto = rampa(f, ini + 22, ini + 36, salida);
  const barra = rampa(f, ini + 30, ini + 40, salida);
  const stem = spring({ frame: f - (ini + 34), fps, config: { damping: 12, stiffness: 140 } });
  return (
    <svg viewBox={LOGO_STEM_VIEWBOX} style={{ height: alto, width: (alto * vw) / vh, overflow: 'visible' }}>
      {ROMBOS.map((r, k) => {
        const t = spring({ frame: f - (ini + 4 + k * 4), fps, config: { damping: 13, stiffness: 120, mass: 0.9 } });
        return (
          <path
            key={k}
            d={r.p.d}
            fill={r.p.fill}
            opacity={Math.min(1, t * 1.6)}
            style={{ transformBox: 'view-box', transformOrigin: `${r.cx - vx}px ${r.cy - vy}px`, transform: `translate(${(1 - t) * r.dx}px, ${(1 - t) * r.dy}px) rotate(${(1 - t) * 180}deg) scale(${0.4 + 0.6 * t})` }}
          />
        );
      })}
      <g style={{ clipPath: `inset(0 ${(1 - texto) * 100}% 0 0)` }}>
        <path d={LOGO_STEM.aceleradores.d} fill={LOGO_STEM.aceleradores.fill} />
      </g>
      <path d={LOGO_STEM.barra.d} fill={LOGO_STEM.barra.fill} style={{ transformBox: 'fill-box', transformOrigin: '50% 50%', transform: `scaleX(${barra})` }} />
      <path d={LOGO_STEM.stem.d} fill={LOGO_STEM.stem.fill} opacity={Math.min(1, stem * 1.5)} style={{ transformBox: 'fill-box', transformOrigin: '50% 100%', transform: `translateY(${(1 - stem) * 30}px) scale(${0.85 + 0.15 * stem})` }} />
    </svg>
  );
};

const Cierre: React.FC = () => {
  const f = useCurrentFrame();
  const ini = fr(EV.cierre);
  if (f < ini) return null;
  const barrido = rampa(f, ini, ini + 12, salida);
  const fila = ini + 46; // los logos institucionales entran cuando el sello ya está armado
  const tags = rampa(f, fila + 22, fila + 34, salida);
  const azul = rampa(f, QS_DUR - 12, QS_DUR - 1);
  return (
    <AbsoluteFill style={{ clipPath: `inset(0 ${(1 - barrido) * 100}% 0 0)` }}>
      <AbsoluteFill style={{ background: '#F2F4FA' }} />
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'flex-start', flexDirection: 'column', paddingTop: 92 }}>
        <LogoStem ini={ini} alto={400} />
        <div style={{ width: 1500 * rampa(f, fila - 4, fila + 10, salida), height: 2, background: 'rgba(28,53,103,0.14)', margin: '58px 0 46px' }} />
        <div style={{ display: 'flex', alignItems: 'center', height: 200 }}>
          {LOGOS.map((l, k) => {
            const e = rampa(f, fila + k * 3, fila + 14 + k * 3, salida);
            return (
              <Fragment key={l.archivo}>
                {k > 0 ? <div style={{ width: 2, height: 120, margin: '0 30px', background: 'rgba(28,53,103,0.16)', opacity: e }} /> : null}
                <Img src={staticFile(`logos/${l.archivo}`)} style={{ height: LOGO_K / Math.sqrt(l.aspecto), opacity: e, translate: `0px ${(1 - e) * 18}px` }} />
              </Fragment>
            );
          })}
        </div>
        <div style={{ marginTop: 34, fontWeight: 700, fontSize: 40, opacity: tags, translate: `0px ${(1 - tags) * 16}px`, display: 'flex', gap: 26 }}>
          {HASHTAGS.map((h, k) => (
            <span key={h} style={{ color: k === 1 ? '#D91328' : '#1C3567' }}>
              {h}
            </span>
          ))}
        </div>
      </AbsoluteFill>
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 30, textAlign: 'center', fontWeight: 600, fontSize: 20, color: 'rgba(28,53,103,0.6)', opacity: tags }}>{AVISO_IA}</div>
      <AbsoluteFill style={{ background: C.fondoB, opacity: azul }} />
    </AbsoluteFill>
  );
};

export const QSCarreras: React.FC = () => {
  const f = useCurrentFrame();
  const desdeEj = palabra('Algunos') / T.fps;
  const ejemplos = QS_EJEMPLO_AREA.map((e) => palabra(e.palabra, desdeEj));
  // botón protagonista: el área que se está nombrando
  let activo = LLEGADAS.reduce((acc, l, i) => (f >= l && f < SALIDAS[i] ? i : acc), -1);
  ejemplos.forEach((e, i) => {
    if (f >= e - 3 && f < (ejemplos[i + 1] ?? palabra('Cada')) - 3) activo = i;
  });
  return (
    <AbsoluteFill style={{ fontFamily: FONT, background: C.fondoB }}>
      {/* tras el corte seco al primer plano del robot, la toma se acerca hacia la derecha para dejar libre la columna del texto */}
      <OffthreadVideo src={staticFile('serie/qs_rampa.mp4')} muted style={{ width: W, height: H, objectFit: 'cover', scale: f >= CORTE_ROBOT ? '1.2' : '1', transformOrigin: '0% 50%' }} />
      {/* velo a la izquierda: el texto se lee sobre cualquier momento de la toma */}
      <AbsoluteFill style={{ background: 'linear-gradient(90deg, rgba(4,10,34,0.66) 0%, rgba(4,10,34,0.44) 30%, rgba(4,10,34,0) 54%)' }} />
      <Apertura />
      <Bloque lineas={QS_LETRAS.lineas} clave={QS_LETRAS.clave} entradas={[palabra('Cuatro'), palabra('que', 5), palabra('carreras', 7)]} tam={88} fin={LLEGADAS[0] - 2} />
      {AREAS.map((_, i) => (
        <Ficha key={i} i={i} />
      ))}
      <Mundo />
      <Ejemplos />
      <Juntas />
      <Robot />
      <Pregunta />
      <BloqueSigla
        left={BLOQUE.left}
        top={BLOQUE.top}
        entra={palabra('cuatro')}
        encendidos={LLEGADAS}
        activo={activo}
        latidos={[palabra('letras')]}
        destello={palabra('mundo', EV.mundo)}
        sale={palabra('Cada') - 4}
        colores={COLORES_STEM}
      />
      <Cierre />
      <Audio src={staticFile('serie/qs_audio.wav')} />
    </AbsoluteFill>
  );
};
