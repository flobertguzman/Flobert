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

- **Aprobado:** guion y storyboard (`storyboard/c1.jpg` … `c8.jpg`, hoja en `storyboard_hoja.jpg`).
- **Cuenta:** generar en la cuenta privada de Higgsfield (decisión del usuario). Los cuadros ya generados están en esa cuenta, pero conviene subirlos de nuevo desde `storyboard/` (`media_upload` → PUT → `media_confirm`).
- **Siguiente:** toma continua con `seedance_2_5`, modo `omni_reference`, 720p 16:9. Son 7 tramos encadenados con `start_image`/`end_image` (C1→C2 … C7→C8). Después se unen con `herramientas/une_tramos.py`, se aplica el speed ramp con `herramientas/rampa.py` (tiempos nuevos) y se monta en Remotion igual que E01. Duraciones de fuente aproximadas: 8 · 4 · 4 · 4 · 5 · 10 · 8 s.
- **Prompts:** objetos genéricos, sin logos ni texto ni números; deben describir el movimiento de cámara y terminar exactamente en la composición del cuadro final, sin contradecirla.
