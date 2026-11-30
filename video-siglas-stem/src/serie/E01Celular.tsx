// Episodio 1 «¿Cuál de las cuatro? · El celular» — 16:9, 1920×1080.
// Fondo: la toma continua de Seedance con speed ramping (public/serie/e01_rampa.mp4, generada por herramientas/rampa.py).
// Encima: títulos, botones S·T·E·M, líneas guía, sello, Camila y Elías, y el cierre MESCyT.
import { AbsoluteFill, Audio, Img, OffthreadVideo, staticFile, useCurrentFrame } from 'remotion';
import { Sello, Titular } from '../componentes/collage';
import { FONT, SCRIPT } from '../fonts';
import { C, SCRIPT_ROT, SOMBRA_PERSONA, mezcla, rampa, salida, suave } from '../marca';
import { BOTON, BloqueSigla, HUECO, posBoton } from './BloqueSigla';
import { AREAS, AVISO_IA, HASHTAGS, PREGUNTA, PREGUNTA_CUENTA, SELLO, TITULAR, TITULO } from './contenido';
import T from './e01_tiempos.json';

export const E01_FPS = T.fps;
export const E01_DUR = Math.round(T.duracion * T.fps);
const W = 1920;
const H = 1080;
const MX = 110;
const fr = (s: number) => Math.round(s * T.fps);
const EV = T.eventos;

const BLOQUE = { left: MX, top: H - 110 - (BOTON * 2 + HUECO) };
const LLEGADAS = [EV.S, EV.T, EV.E, EV.M].map(fr);
// cada área se va justo antes del siguiente tramo rápido del ramp
const SALIDAS = [7.7, 9.79, 12.05, 14.66].map(fr);
const OBJETIVOS = [T.objetivos.S, T.objetivos.T, T.objetivos.E, T.objetivos.M];

const vida = (f: number, a: number, b: number, dentro = 8, fuera = 7) => rampa(f, a, a + dentro, salida) * (1 - rampa(f, b - fuera, b, suave));

// ───────── Título del gancho ─────────
const Titulo: React.FC = () => {
  const f = useCurrentFrame();
  const v = vida(f, fr(EV.titulo), LLEGADAS[0] - 2, 1, 8);
  return (
    <div style={{ position: 'absolute', left: MX, top: 110, opacity: v }}>
      {TITULO.lineas.map((l, i) => (
        <Titular key={l} entra={fr(EV.titulo) + i * 4} dur={12}>
          <span style={{ fontWeight: 900, fontSize: 88, lineHeight: 1.02, letterSpacing: -2.5, color: C.blanco }}>
            {l.split(' ').map((p, k) => (
              <span key={k} style={{ color: p.startsWith(TITULO.clave) ? C.acento : C.blanco }}>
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

// ───────── Cuenta atrás 3-2-1 en un anillo que se vacía ─────────
const Cuenta: React.FC = () => {
  const f = useCurrentFrame();
  const [c3, c2, c1, fin] = EV.cuenta.map(fr);
  const v = vida(f, c3 - 4, LLEGADAS[0] - 3, 6, 6);
  const n = f < c2 ? 3 : f < c1 ? 2 : 1;
  const desde = n === 3 ? c3 : n === 2 ? c2 : c1;
  const pop = rampa(f, desde, desde + 7, salida);
  const vacio = rampa(f, c3, fin, (t) => t);
  const R = 74;
  const L = 2 * Math.PI * R;
  return (
    <div style={{ position: 'absolute', left: MX, top: 352, opacity: v }}>
      <div style={{ fontWeight: 700, fontSize: 56, color: C.suave, letterSpacing: -1 }}>{PREGUNTA_CUENTA.texto}</div>
      <div style={{ position: 'absolute', left: 470, top: -54, width: 170, height: 170 }}>
        <svg width={170} height={170} style={{ position: 'absolute', inset: 0, rotate: '-90deg' }}>
          <circle cx={85} cy={85} r={R} fill="rgba(8,18,56,0.35)" stroke="rgba(255,255,255,0.18)" strokeWidth={8} />
          <circle cx={85} cy={85} r={R} fill="none" stroke={C.blanco} strokeWidth={8} strokeLinecap="round" strokeDasharray={`${L * (1 - vacio) * 0.82} ${L}`} />
          <circle cx={85} cy={85} r={R} fill="none" stroke={C.acento} strokeWidth={8} strokeLinecap="round" strokeDasharray={`${L * (1 - vacio) * 0.16} ${L}`} strokeDashoffset={-L * (1 - vacio) * 0.84} />
        </svg>
        <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 900, fontSize: 104, color: C.blanco, scale: String(1.5 - 0.5 * pop), opacity: f >= fin ? 1 - rampa(f, fin, fin + 6) : pop }}>
          {n}
        </div>
      </div>
    </div>
  );
};

// ───────── Ficha de cada área: justificación + chip + línea guía al celular ─────────
const Ficha: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame();
  const a = AREAS[i];
  const ini = LLEGADAS[i];
  const fin = SALIDAS[i];
  const v = vida(f, ini, fin, 6, 6);
  if (v <= 0) return null;
  const chip = rampa(f, ini + 8, ini + 18, salida);
  // línea guía: del borde derecho del botón al punto del celular
  const b = posBoton(i);
  const sx = BLOQUE.left + b.x + BOTON + 6;
  const sy = BLOQUE.top + b.y + BOTON / 2;
  const tx = OBJETIVOS[i][0] * W;
  const ty = OBJETIVOS[i][1] * H;
  const traza = rampa(f, ini + 3, ini + 15, salida);
  const marca = rampa(f, ini + 12, ini + 20, salida);
  const pulso = ((f - ini) % 24) / 24;
  const d = `M ${sx} ${sy} C ${sx + 260} ${sy}, ${tx - 320} ${ty + 40}, ${tx} ${ty}`;
  return (
    <>
      <svg width={W} height={H} style={{ position: 'absolute', inset: 0, opacity: v }}>
        <path d={d} fill="none" stroke="rgba(4,10,34,0.45)" strokeWidth={9} strokeLinecap="round" pathLength={1} strokeDasharray={`${traza} 1`} />
        <path d={d} fill="none" stroke={C.blanco} strokeWidth={4} strokeLinecap="round" pathLength={1} strokeDasharray={`${traza} 1`} />
        <circle cx={sx} cy={sy} r={7} fill={C.blanco} opacity={traza > 0 ? 1 : 0} />
        <circle cx={tx} cy={ty} r={18 * marca} fill="none" stroke={C.blanco} strokeWidth={4} />
        <circle cx={tx} cy={ty} r={7 * marca} fill={C.acento} />
        <circle cx={tx} cy={ty} r={18 + 30 * pulso} fill="none" stroke={C.cian} strokeWidth={3} opacity={marca * (1 - pulso)} />
      </svg>
      <div style={{ position: 'absolute', left: MX, top: 112, opacity: v, translate: `${(1 - v) * -40}px 0px` }}>
        <div style={{ fontWeight: 800, fontSize: 30, letterSpacing: 5, color: C.acento, marginBottom: 14 }}>
          {a.letra} · {a.espanol.toUpperCase()}
        </div>
        {a.justificacion.map((l, k) => (
          <Titular key={l} entra={ini + 2 + k * 4} dur={12}>
            <span style={{ fontWeight: 900, fontSize: 74, lineHeight: 1.04, letterSpacing: -2, color: C.blanco }}>{l}</span>
          </Titular>
        ))}
        <div
          style={{
            display: 'inline-block',
            marginTop: 26,
            padding: '12px 22px',
            borderRadius: 999,
            background: C.acento,
            color: C.blanco,
            fontWeight: 800,
            fontSize: 30,
            letterSpacing: 0.5,
            opacity: chip,
            scale: String(0.8 + 0.2 * chip),
            transformOrigin: '0% 50%',
            boxShadow: '0 12px 30px rgba(4,10,34,0.35)',
          }}
        >
          {a.chip}
        </div>
      </div>
    </>
  );
};

// ───────── ¡Las cuatro! ─────────
const Chispas: React.FC<{ x: number; y: number; desde: number }> = ({ x, y, desde }) => {
  const f = useCurrentFrame();
  const t = rampa(f, desde, desde + 22, salida);
  if (f < desde || t >= 1) return null;
  return (
    <>
      {Array.from({ length: 18 }, (_, k) => {
        const ang = (k / 18) * Math.PI * 2 + 0.3;
        const r = (90 + (k % 3) * 40) * t;
        const col = k % 3 === 0 ? C.acento : k % 3 === 1 ? C.cian : C.blanco;
        return <div key={k} style={{ position: 'absolute', left: x + Math.cos(ang) * r * 2.2, top: y + Math.sin(ang) * r, width: 10, height: 10, borderRadius: 5, background: col, opacity: 1 - t, scale: String(1 - 0.6 * t) }} />;
      })}
    </>
  );
};

const Cuatro: React.FC = () => {
  const f = useCurrentFrame();
  const ini = fr(EV.cuatro);
  const v = 1 - rampa(f, fr(EV.titular) - 8, fr(EV.titular));
  if (f < ini || v <= 0) return null;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: v }}>
      <Sello texto={SELLO.texto} fondo={C.acento} color={C.blanco} left={MX} top={150} rot={-4} entra={ini} tam={118} origen="20% 50%" />
      <Chispas x={MX + 330} y={210} desde={ini + 4} />
    </div>
  );
};

// ───────── Titular y pregunta final ─────────
const TitularFinal: React.FC = () => {
  const f = useCurrentFrame();
  const ini = fr(EV.titular);
  const v = vida(f, ini, fr(EV.pregunta) - 1, 1, 8);
  if (v <= 0) return null;
  return (
    <div style={{ position: 'absolute', left: MX, top: 112, opacity: v }}>
      {TITULAR.lineas.map((l, k) => (
        <Titular key={l} entra={ini + k * 6} dur={12}>
          <span style={{ fontWeight: 900, fontSize: 70, lineHeight: 1.06, letterSpacing: -2, color: l === TITULAR.clave ? C.acento : C.blanco }}>{l}</span>
        </Titular>
      ))}
    </div>
  );
};

const Pregunta: React.FC = () => {
  const f = useCurrentFrame();
  const ini = fr(EV.pregunta);
  const v = vida(f, ini, fr(EV.cierre) + 10, 1, 1);
  if (v <= 0) return null;
  const c = rampa(f, ini + 8, ini + 20, salida);
  return (
    <div style={{ position: 'absolute', left: MX, top: 140, opacity: v }}>
      <Titular entra={ini} dur={12}>
        <span style={{ fontWeight: 900, fontSize: 74, letterSpacing: -2, color: C.blanco }}>{PREGUNTA.antes}</span>
      </Titular>
      <div style={{ marginTop: 4, display: 'flex', alignItems: 'baseline', gap: 6 }}>
        <span style={{ fontFamily: SCRIPT, fontWeight: 700, fontSize: 168, lineHeight: 1, color: C.acento, rotate: `${SCRIPT_ROT}deg`, display: 'inline-block', opacity: c, scale: String(0.85 + 0.15 * c), transformOrigin: '0% 70%' }}>
          {PREGUNTA.clave}
        </span>
        <span style={{ fontWeight: 900, fontSize: 96, color: C.blanco, opacity: c }}>{PREGUNTA.despues}</span>
      </div>
    </div>
  );
};

// ───────── Camila y Elías ─────────
const Pareja: React.FC = () => {
  const f = useCurrentFrame();
  const ini = fr(EV.cuatro) + 4;
  const t = rampa(f, ini, ini + 18, salida);
  if (f < ini) return null;
  const alto = 900;
  const ancho = (alto * 865) / 1054;
  const resp = Math.sin((f - ini) / 24) * 4 * t;
  return (
    <Img
      src={staticFile('personas/pareja_senalando.png')}
      style={{
        position: 'absolute',
        width: ancho,
        height: alto,
        left: W - ancho - 70,
        top: H - alto + 60 + (1 - t) * 520 + resp,
        transform: 'scaleX(-1)', // Elías señala hacia el celular
        filter: `${SOMBRA_PERSONA} saturate(0.96)`,
        opacity: Math.min(1, t * 1.6),
      }}
    />
  );
};

// ───────── Cierre MESCyT (fondo claro: el logo oficial es azul y rojo) ─────────
const Cierre: React.FC = () => {
  const f = useCurrentFrame();
  const ini = fr(EV.cierre);
  if (f < ini) return null;
  const barrido = rampa(f, ini, ini + 12, salida);
  const logo = rampa(f, ini + 6, ini + 20, salida);
  const linea = rampa(f, ini + 10, ini + 22, salida);
  const tags = rampa(f, ini + 12, ini + 24, salida);
  const azul = rampa(f, E01_DUR - 9, E01_DUR - 1);
  return (
    <AbsoluteFill style={{ clipPath: `inset(0 ${(1 - barrido) * 100}% 0 0)` }}>
      <AbsoluteFill style={{ background: '#F2F4FA' }} />
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'column' }}>
        <Img src={staticFile('logo_mescyt_h.png')} style={{ width: 900, opacity: logo, scale: String(mezcla(0.94, 1, logo)) }} />
        <div style={{ width: 120 * linea, height: 8, background: C.rojo, margin: '46px 0 34px' }} />
        <div style={{ fontWeight: 700, fontSize: 52, color: C.azul, opacity: tags, translate: `0px ${(1 - tags) * 20}px`, display: 'flex', gap: 28 }}>
          {HASHTAGS.map((h, k) => (
            <span key={h} style={{ color: k === 1 ? C.rojo : C.azul }}>
              {h}
            </span>
          ))}
        </div>
      </AbsoluteFill>
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 44, textAlign: 'center', fontWeight: 600, fontSize: 22, color: 'rgba(36,58,117,0.6)', opacity: tags }}>{AVISO_IA}</div>
      <AbsoluteFill style={{ background: C.fondoB, opacity: azul }} />
    </AbsoluteFill>
  );
};

export const E01Celular: React.FC = () => {
  const f = useCurrentFrame();
  const todos = fr(EV.cuatro);
  const activo = LLEGADAS.reduce((acc, l, i) => (f >= l && f < SALIDAS[i] ? i : acc), -1);
  return (
    <AbsoluteFill style={{ fontFamily: FONT, background: C.fondoB }}>
      <OffthreadVideo src={staticFile('serie/e01_rampa.mp4')} muted style={{ width: W, height: H, objectFit: 'cover' }} />
      {/* velo a la izquierda para que el texto se lea sobre cualquier momento de la toma */}
      <AbsoluteFill style={{ background: 'linear-gradient(90deg, rgba(4,10,34,0.62) 0%, rgba(4,10,34,0.42) 28%, rgba(4,10,34,0) 52%)' }} />
      <Titulo />
      <Cuenta />
      {AREAS.map((_, i) => (
        <Ficha key={i} i={i} />
      ))}
      <Cuatro />
      <TitularFinal />
      <Pregunta />
      <Pareja />
      <BloqueSigla
        left={BLOQUE.left}
        top={BLOQUE.top}
        entra={8}
        encendidos={LLEGADAS}
        activo={activo}
        latidos={EV.cuenta.slice(0, 3).map(fr)}
        destello={todos}
        sale={fr(EV.cierre) - 4}
      />
      <Cierre />
      <Audio src={staticFile('serie/e01_audio.wav')} />
    </AbsoluteFill>
  );
};
