# «¿Qué son las carreras STEM?» · video explicativo 16:9 (propuesta v1)

Aceleradores STEM · MESCyT · 1920×1080 · 30 fps · ≈ 50 s.
Mismo mundo visual que el episodio 1 «El celular»: estudio azul marino, pedestal de vidrio esmerilado y banda de vidrio con franja roja que conecta las tomas. Es un plano secuencia sin cortes (Seedance 2.5 encadenando los cuadros del storyboard) con speed ramp sincronizado a la música. Los títulos, los botones S·T·E·M y el cierre van en Remotion.

**Texto:** solo texto aprobado. Se reutiliza la locución aprobada de «Vivi» (`audio/voz_original/`) y los textos del brief §6. No hay copy nuevo que necesite aprobación.

| Tiempo | Cuadro / cámara | Locución (aprobada) | En pantalla (izquierda) |
|---|---|---|---|
| 0:00–0:08,6 | **C1 · Apertura.** Cuatro cubos de vidrio flotan sobre el pedestal y la banda pasa entre ellos. La cámara avanza despacio y luego hace un barrido rápido hacia la ciencia. | «¿Qué son las carreras STEM?» · «Son cuatro áreas para entender el mundo.» · «Cuatro letras que reúnen muchas carreras.» | ¿Qué son las carreras **STEM**? → los cuatro botones S·T·E·M (los mismos de E01), apagados |
| 0:08,6–0:11,3 | **C2 · Ciencia.** Hélice de ADN de vidrio, matraz y molécula. | «S, de Science: ciencia.» | Se enciende la **S** · Biología · Química · Física |
| 0:11,3–0:14,4 | **C3 · Tecnología.** Microchip con pistas de luz y paneles con íconos. | «T, de Technology: tecnología.» | **T** · Informática · Desarrollo de software |
| 0:14,4–0:17,0 | **C4 · Ingeniería.** Maqueta de puente atirantado y engranajes. | «E, de Engineering: ingeniería.» | **E** · Civil · Eléctrica · Mecánica · Industrial |
| 0:17,0–0:20,2 | **C5 · Matemáticas.** Sólidos geométricos de vidrio, curva de luz y compás. | «M, de Mathematics: matemáticas.» | **M** · Matemáticas · Estadística |
| 0:20,2–0:34 | **C6 · El mundo.** Globo terráqueo de vidrio, con la banda en órbita y los cuatro objetos girando alrededor. La cámara orbita lento. | «Estudian cómo funciona el mundo y nos ayudan a investigar, crear herramientas y resolver problemas.» · «Algunos ejemplos de carreras STEM: biología, informática, ingeniería civil y estadística.» | INVESTIGAR · CREAR HERRAMIENTAS · RESOLVER PROBLEMAS → cuatro fichas de ejemplo, que entran cuando se nombran |
| 0:34–0:44 | **C7 · Trabajan juntas.** Los cuatro objetos convergen y se arma el robot, que saluda. La banda lo envuelve. | «Cada área tiene sus propias carreras, pero muchas trabajan juntas.» · «Para crear un robot, por ejemplo, se combinan programación, ingeniería y matemáticas.» | Titular «…trabajan **juntas**.» → Programación + Ingeniería + Matemáticas **= un robot** |
| 0:44–0:47 | **C8 · Pregunta.** La cámara se aleja: el robot y los cuatro objetos en órbita. | «¿Qué área te da más curiosidad?» | ¿Qué área te da más *curiosidad?* (Caveat) |
| 0:47–0:50,5 | Cierre MESCyT en fondo claro (el mismo de E01): logo y hashtags. Fundido a azul. | — (música) | #CarrerasSTEM #ExploraSTEMRD #MESCyT |

**Audio:** voz «Vivi» a −17 LUFS. Música generada con ramping, que baja mientras se habla. Efectos sintetizados (whoosh en cada barrido, campana por letra con las mismas notas de E01). Master a −15 LUFS.

**Costo estimado:** storyboard ≈ 16 créditos · toma continua Seedance 2.5 a 720p ≈ 43 s de fuente ≈ 300 créditos · música ≈ 15 créditos.

---

## Estado y siguiente paso

- **Entregado v3:** `QS_carreras_16x9_v3.mp4`, 1920×1080, 30 fps, 52 s, −15 LUFS. Los efectos son solo whooshes (desde la v2). El cierre muestra los logos de las instituciones participantes: MESCyT, Educación, MICM, Laboratorio de Políticas Públicas (LABPP) y MINPRE. Se preparan con `herramientas/logos_cierre.py` a partir del paquete «Logos Acelerador STEM» y quedan en `public/logos/`.
- **Toma:** 7 tramos de `seedance_2_5` (ids en `seedance/jobs.txt`, videos en `seedance/tramos/`). Se unen a 24 fps con `herramientas/une_tramos.py … --fps 24` y se rampan con `herramientas/rampa.py out/qs/toma.mp4 public/serie/qs_rampa.mp4 src/serie/qs_tiempos.json`. Cada transformación cae en su letra: ADN 8,75 s · chip 11,4 · puente 14,5 · sólidos 17,15 · globo 21,2 · robot 38,6.
- **Audio:** `herramientas/audio_qs.py` (voz de Vivi del reel, música con la voz por encima y whooshes) → `public/serie/qs_audio.wav`.
- **Montaje:** composición `Que-son-STEM-16x9` (`src/serie/QSCarreras.tsx`). Todo el texto está en `src/serie/qs_contenido.ts`. Para revisar fotogramas sueltos: `node herramientas/muestras_qs.mjs 140 335 …`.
- **Pendiente (igual que E01):** aprobación del MESCyT de los textos, decidir si se queda «Imágenes y música generadas con IA», versión 9:16.
