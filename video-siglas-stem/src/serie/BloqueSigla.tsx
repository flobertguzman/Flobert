// Los cuatro botones S·T·E·M en cuadrícula 2×2. Apagados: vidrio blanco. Encendidos: su «mundo» detrás.
import type { CSSProperties } from 'react';
import { useCurrentFrame } from 'remotion';
import { MundoCiencia, MundoIngenieria, MundoMatematicas, MundoTecnologia } from '../componentes/mundos';
import { C, mezcla, rampa, salida } from '../marca';
import { AREAS } from './contenido';

export const BOTON = 196;
export const HUECO = 20;

const MUNDOS = [MundoCiencia, MundoTecnologia, MundoIngenieria, MundoMatematicas];
// S y M van sobre mundo claro (letra azul); T y E sobre mundo oscuro (letra blanca).
const LETRA_ENCENDIDA = [C.azul, C.blanco, C.blanco, C.azul];
const CLARO = [true, false, false, true];

/** Esquina superior izquierda de cada botón dentro del bloque. */
export const posBoton = (i: number) => ({ x: (i % 2) * (BOTON + HUECO), y: Math.floor(i / 2) * (BOTON + HUECO) });

export const BloqueSigla: React.FC<{
  left: number;
  top: number;
  entra: number;
  encendidos: number[]; // fotograma en que se enciende cada botón
  activo: number; // índice del botón protagonista ahora (−1 = ninguno)
  latidos?: number[]; // fotogramas en que todos laten (cuenta atrás)
  destello?: number; // fotograma en que los cuatro destellan juntos
  sale?: number;
  colores?: { fondo: string; letra: string }[]; // encendidos en color plano (paleta del logo) en vez de su «mundo»
}> = ({ left, top, entra, encendidos, activo, latidos = [], destello, sale, colores }) => {
  const f = useCurrentFrame();
  const fuera = sale === undefined ? 0 : rampa(f, sale, sale + 10);
  return (
    <div style={{ position: 'absolute', left, top, opacity: 1 - fuera, translate: `${-fuera * 60}px 0px` }}>
      {AREAS.map((a, i) => {
        const { x, y } = posBoton(i);
        const e = rampa(f, encendidos[i], encendidos[i] + 10, salida);
        const aparece = rampa(f, entra + i * 3, entra + i * 3 + 14, salida);
        const latido = latidos.reduce((m, l) => Math.max(m, f >= l ? Math.exp(-(f - l) / 4) : 0), 0);
        const golpe = f >= encendidos[i] ? Math.exp(-(f - encendidos[i]) / 5) : 0;
        const flash = destello !== undefined && f >= destello + i * 2 ? Math.exp(-(f - destello - i * 2) / 6) : 0;
        const protagonista = i === activo ? 1 : 0;
        const Mundo = MUNDOS[i];
        const letra = e > 0.5 ? (colores ? colores[i].letra : LETRA_ENCENDIDA[i]) : C.azul;
        const caja: CSSProperties = {
          position: 'absolute',
          left: x,
          top: y,
          width: BOTON,
          height: BOTON,
          borderRadius: 26,
          overflow: 'hidden',
          border: `${mezcla(3, 5, e)}px solid rgba(255,255,255,${mezcla(0.75, 1, e)})`,
          background: colores ? `color-mix(in srgb, ${colores[i].fondo} ${e * 100}%, rgba(255,255,255,0.4))` : `rgba(255,255,255,${0.4 * (1 - e)})`,
          backdropFilter: 'blur(6px)',
          boxShadow: `0 18px 40px rgba(4,10,34,0.35)${protagonista ? ', 0 0 46px rgba(127,227,255,0.55)' : ''}${flash > 0.01 ? `, 0 0 ${60 * flash}px rgba(255,255,255,${0.8 * flash})` : ''}`,
          scale: String(aparece * (1 + 0.04 * latido + 0.08 * golpe + 0.06 * flash)),
          opacity: aparece,
          boxSizing: 'border-box',
        };
        return (
          <div key={a.letra} style={caja}>
            <div style={{ position: 'absolute', inset: 0, opacity: e * (colores ? 0.22 : 0.75), mixBlendMode: colores ? 'soft-light' : undefined }}>
              <Mundo ancho={BOTON} alto={BOTON} desfase={i * 20} />
            </div>
            {/* franja limpia bajo el nombre del área: el trío letra–inglés–español se lee sin nada encima */}
            <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 76, opacity: colores ? 0 : e, background: CLARO[i] ? 'rgba(242,244,250,0.92)' : 'rgba(14,29,77,0.86)' }} />
            <div
              style={{
                position: 'absolute',
                left: 0,
                right: 0,
                top: 14,
                textAlign: 'center',
                fontWeight: 900,
                fontSize: 104,
                lineHeight: 1,
                color: letra,
                textShadow: e > 0.5 && !colores ? (CLARO[i] ? '0 0 18px rgba(255,255,255,0.95)' : '0 0 18px rgba(4,10,34,0.9)') : undefined,
              }}
            >
              {a.letra}
            </div>
            <div style={{ position: 'absolute', left: 0, right: 0, bottom: 16, textAlign: 'center', lineHeight: 1.12, color: letra }}>
              <div style={{ fontWeight: 600, fontSize: 21, opacity: 0.85 }}>{a.ingles}</div>
              <div style={{ fontWeight: 800, fontSize: 26 }}>{a.espanol}</div>
            </div>
          </div>
        );
      })}
    </div>
  );
};
