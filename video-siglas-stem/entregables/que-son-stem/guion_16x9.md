# «¿Qué son las carreras STEM?» · video explicativo 16:9 (v5)

Aceleradores STEM · MESCyT · 1920×1080 · 30 fps · ≈ 50 s.
Mismo mundo visual que el episodio 1 «El celular»: estudio azul marino, pedestal de vidrio esmerilado y banda de vidrio con franja roja que conecta las tomas. Es un plano secuencia sin cortes (Seedance 2.5 encadenando los cuadros del storyboard) con speed ramp sincronizado a la música. Los títulos, los botones S·T·E·M y el cierre van en Remotion.

**Texto:** solo texto aprobado (brief §6). No hay copy nuevo que necesite aprobación. Desde la v4 la locución es de **Valentina** (`audio/voz_valentina/`).

| Tiempo | Cuadro / cámara | Locución (aprobada) | En pantalla (izquierda) |
|---|---|---|---|
| 0:00–0:08,6 | **C1 · Apertura.** Cuatro cubos de vidrio con los colores del logo (azul, celeste, crema y rojo) entran volando uno a uno, girando, a cámara lenta, y se alinean sobre el pedestal. En «Cuatro letras» brillan; luego estallan en un remolino de partículas de vidrio que forma el ADN (la transición de la v3). | «¿Qué son las carreras STEM?» · «Son cuatro áreas para entender el mundo.» · «Cuatro letras que reúnen muchas carreras.» | ¿Qué son las carreras **STEM**? → los cuatro botones S·T·E·M, apagados; cada uno se enciende con su color del logo |
| 0:08,6–0:11,3 | **C2 · Ciencia.** Hélice de ADN de vidrio, matraz y molécula. | «S, de Science: ciencia.» | Se enciende la **S** · Biología · Química · Física |
| 0:11,3–0:14,4 | **C3 · Tecnología.** Microchip con pistas de luz y paneles con íconos. | «T, de Technology: tecnología.» | **T** · Informática · Desarrollo de software |
| 0:14,4–0:17,0 | **C4 · Ingeniería.** Maqueta de puente atirantado y engranajes. | «E, de Engineering: ingeniería.» | **E** · Civil · Eléctrica · Mecánica · Industrial |
| 0:17,0–0:20,2 | **C5 · Matemáticas.** Sólidos geométricos de vidrio, curva de luz y compás. | «M, de Mathematics: matemáticas.» | **M** · Matemáticas · Estadística |
| 0:20,2–0:34 | **C6 · El mundo.** Globo terráqueo de vidrio, con la banda en órbita y los cuatro objetos girando alrededor. La cámara orbita lento. | «Estudian cómo funciona el mundo y nos ayudan a investigar, crear herramientas y resolver problemas.» · «Algunos ejemplos de carreras STEM: biología, informática, ingeniería civil y estadística.» | INVESTIGAR · CREAR HERRAMIENTAS · RESOLVER PROBLEMAS → cuatro fichas de ejemplo, que entran cuando se nombran |
| 0:34–0:44 | **C7 · Trabajan juntas.** Los cuatro objetos convergen en un destello (en «juntas»). Del destello cae el robot de fieltro: aterriza con peso, rebota y saluda. La banda lo envuelve. Siempre en plano abierto (v5). | «Cada área tiene sus propias carreras, pero muchas trabajan juntas.» · «Para crear un robot, por ejemplo, se combinan programación, ingeniería y matemáticas.» | Titular «…trabajan **juntas**.» → Programación + Ingeniería + Matemáticas **= un robot** |
| 0:44–0:47 | **C8 · Pregunta.** El robot se agacha, salta y, al caer, levanta los brazos y guiña. ADN, engranaje y cristal giran alrededor. | «¿Qué área te da más curiosidad?» | ¿Qué área te da más *curiosidad?* (Caveat) |
| 0:47–0:52 | Cierre en fondo claro. Primero se arma el logo «Aceleradores STEM»: los cuatro rombos llegan girando, luego entran ACELERADORES, la barra roja y STEM. Debajo aparecen los logos de MESCyT, Educación, MICM, LABPP y MINPRE, y después los hashtags. Fundido a azul. | — (música) | #CarrerasSTEM #ExploraSTEMRD #MESCyT |

**Audio (v4):** voz de Valentina, generada en Magnific con ElevenLabs v4, acento dominicano y etiquetas de emoción por frase. Música «B», tropical/afro-house generada en Magnific con ElevenLabs Music v2 (`audio/musica/musica_qs_v4.mp3`); baja mientras se habla. Efectos: solo whooshes. Master a −15 LUFS.

**Costo estimado:** storyboard ≈ 16 créditos · toma continua Seedance 2.5 a 720p ≈ 43 s de fuente ≈ 300 créditos · música ≈ 15 créditos.

---

## Estado y siguiente paso

- **Entregado v5:** `QS_carreras_16x9_v5.mp4`. Respecto a la v4:
  - entrada de los cubos más viva;
  - vuelve la transición a Science en remolino de partículas;
  - el robot ya no tiene corte a primer plano.

  Tramos nuevos en `seedance/tramos_v5/`: `t1a`, el elegido, y `t1b`, la alternativa de la entrada; `t7b`, el elegido, y `t7a`, la alternativa del robot. Se unen sin `--cortes`:
  ```
  une_tramos.py out/qs/toma.mp4 tramos_v5/t1a.mp4 tramos/tramo_2_3.mp4 … tramos/tramo_5_6.mp4 tramos_v5/t6.mp4 tramos_v5/t7b.mp4 --fps 24
  ```
- **v4 (para comparar):** `QS_carreras_16x9_v4.mp4`. Tiene la misma voz, música y cierre; cambian la entrada y el robot (corte a primer plano con zoom ×1,2).
- **Entregado v4:** `QS_carreras_16x9_v4.mp4`, 1920×1080, 30 fps, 52 s, −15 LUFS. Cambios respecto a la v3:
  - voz femenina dominicana (Valentina) en vez de Vivi;
  - música más actual (B);
  - cubos y botones S·T·E·M con la paleta del logo: #2888D2, #7DB9E8, #FADCBC, #D91328 y marino #1C3567;
  - robot de fieltro con movimiento físico (aterriza, rebota, salta y guiña);
  - cierre que anima el logo «Aceleradores STEM» y luego muestra las instituciones debajo.
- **Logo:** `public/logos/aceleradores_stem.svg` (color) y `aceleradores_stem_sobre_azul.svg`. La versión animada está en `src/serie/logo_stem.ts`, que contiene los trazos del SVG.
- **Toma:** 7 tramos de `seedance_2_5` (ids en `seedance/jobs.txt`). La v4 rehízo los tramos 1, 6 y 7 (están en `seedance/tramos_v4/`); los demás siguen en `seedance/tramos/`. Los tramos se unen a 24 fps con `herramientas/une_tramos.py … --fps 24 --cortes 6`; el empalme 6→7 va en corte seco porque Seedance reencuadra el arranque del tramo 7. Después se rampan con `herramientas/rampa.py out/qs/toma.mp4 public/serie/qs_rampa.mp4 src/serie/qs_tiempos.json`. Momentos clave de la rampa:

  | Momento | Tiempo |
  |---|---|
  | ADN | 8,75 s |
  | chip | 11,4 s |
  | puente | 14,5 s |
  | sólidos | 17,15 s |
  | globo | 21,2 s |
  | destello | 37,6 s |
  | aterrizaje del robot | 38,7 s |
  | salto | 44,7 s |

  Tras el corte, Remotion acerca la toma ×1,2 hacia la derecha para dejar libre la columna del texto.
- **Audio:** `herramientas/audio_qs.py` → `public/serie/qs_audio.wav`. Los tiempos de cada palabra salen de Magnific (`audio_timing_get`); se guardan en `audio/voz_valentina/tiempos_magnific.json` y se pasan a `src/serie/qs_tiempos.json`.
- **Montaje:** composición `Que-son-STEM-16x9` (`src/serie/QSCarreras.tsx`). Todo el texto está en `src/serie/qs_contenido.ts`. Para revisar fotogramas sueltos: `node herramientas/muestras_qs.mjs 140 335 …`.
- **Pendiente (igual que E01):** aprobación del MESCyT de los textos, decidir si se queda «Imágenes y música generadas con IA», versión 9:16.
