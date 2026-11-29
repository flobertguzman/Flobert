# Brief para Codex — «Capicúa» (30 s, 9:16)

Campaña **Aceleradores STEM · MESCyT** (República Dominicana).
Pieza principal de la nueva tanda: una partida de dominó vista desde arriba, donde cada jugador es un área STEM. La cadena solo se cierra con capicúa cuando juegan las cuatro.

Este brief tiene **dos partes**:
- **Parte A, para Codex:** construir la pieza en Remotion. Primero una versión **animática completamente vectorial** (sin grabación), que sirve para revisar y como plan B. Después, el mismo montaje preparado para recibir la grabación real.
- **Parte B, para el equipo humano:** guía de rodaje de las manos. Codex no puede grabar, pero sí debe producir lo que el rodaje necesita: tarjetas imprimibles y la coreografía exacta.

Para todo lo que es común con la serie, ver **`BRIEF_codex_serie_cual_de_las_cuatro.md`** (en esta misma carpeta):
- punto de partida en el repositorio (sección 3);
- dirección de arte (secciones 5.1, 5.4–5.7);
- texto aprobado (sección 6);
- trampas técnicas (sección 8);
- verificación (sección 9).

---

## 1. Idea y por qué funciona

- **El dominó es el juego de mesa nacional y se juega entre cuatro.** La metáfora de que las áreas trabajan juntas se entiende sin palabras.
- **Cada jugador tiene delante una tarjeta grande** con su letra: S, T, E o M. Al caer cada ficha aparece su rótulo («S · Science · Ciencia») y una carrera aprobada.
- **La última ficha es de M, y la juega una mano de mujer.** Esa ficha encaja en las dos puntas: **capicúa**.
- **No hay marcador ni celebración de una pareja:** la cadena es de los cuatro.
- **La cadena se eleva y se convierte en el robot**, con la frase aprobada literal.

### Errores que la evaluación crítica obliga a evitar
- **Nada de tranque ni de «pasé».** Pasar no es trancar, y si Matemáticas es la que falla se refuerza el miedo a esa materia.
- **No golpear la mesa con los nudillos:** en dominó significa «paso».
- **Nada de alcohol, dinero, colmado ni ambiente de apuesta.**
- **Fichas reales con sus puntos.** Las carreras se sobreimprimen; no sustituyen a los puntos.
- **Sin manos generadas con IA:** las manos son reales o, en la animática, no hay manos.

---

## 2. Coreografía de la jugada (válida en reglas; confirmar con jugadores)

La escena empieza con una **mano avanzada**: ya hay una cadena sobre la mesa. Las dobles van atravesadas, como se juegan.

**Cadena inicial** (de la punta izquierda a la derecha):

```
[4|3] [3|3] [3|0] [0|0] [0|2]       puntas: 4 … 2
```

**Jugadas, en orden de turno: S → T → E → M**

| Turno | Ficha | Punta donde se coloca | Puntas después |
|---|---|---|---|
| S | [4\|1] | izquierda (4) | 1 … 2 |
| T | [2\|6] | derecha (2) | 1 … 6 |
| E | [1\|5] | izquierda (1) | 5 … 6 |
| M | **[5\|6]**, su última ficha | entra en **las dos** puntas (5 y 6) → **capicúa**, y M domina | — |

- **Todas las fichas son distintas**: 9 en total de un juego doble seis.
- Las tarjetas S, T, E y M se colocan alrededor de la mesa **en el sentido de turno habitual**. El sentido lo confirman los jugadores en el rodaje.
- La animática y la grabación siguen exactamente esta coreografía.

---

## 3. Guion fotograma a fotograma (900 fotogramas = 30 s, 30 fps)

«RA» = copy nuevo que requiere aprobación del MESCyT. Todo el texto vive en `src/capicua/contenido.ts` con su marca `ra`.

| Fotogramas | Tiempo | Imagen / animación | Texto en pantalla |
|---|---|---|---|
| 0–60 | 0–2 s | **Gancho.** Primer plano cenital: una ficha cae y golpea la mesa (inserto a 60 fps en la grabación; en la animática, un golpe de escala con vibración breve). | **«¿Quién cierra esta mano?»** (RA) |
| 60–120 | 2–4 s | Plano general cenital: mesa girada 45° (un rombo en el encuadre), cadena inicial y cuatro tarjetas. Arriba aparece la **leyenda fija** con los cuatro tríos (ver 4.2), que se queda hasta el fotograma 600. | — |
| 120–195 | 4–6,5 s | **Juega S** [4\|1]. Al caer: rótulo grande junto a su lado de la mesa y chip de carrera. En la leyenda se resalta S. | **«S · Science · Ciencia»** + chip **Biología** |
| 195–270 | 6,5–9 s | **Juega T** [2\|6]. | **«T · Technology · Tecnología»** + chip **Desarrollo de software** |
| 270–345 | 9–11,5 s | **Juega E** [1\|5]. | **«E · Engineering · Ingeniería»** + chip **Ingeniería civil** |
| 345–420 | 11,5–14 s | **Turno de M.** Las dos puntas (5 y 6) se iluminan con un aro rojo aclarado: se ve que la ficha entra en las dos. La mano de M la sostiene un instante. | **«M · Mathematics · Matemáticas»** + chip **Estadística** · **«Sin matemáticas no hay capicúa.»** (RA) |
| 420–480 | 14–16 s | **Capicúa.** La ficha cae, toda la cadena se ilumina de punta a punta y las cuatro manos chocan los puños sobre la cadena (en la animática, las cuatro tarjetas saltan a la vez). Sin marcador. | **«¡Capicúa!»** en Caveat, rojo aclarado, −4° (única palabra en Caveat) |
| 480–600 | 16–20 s | **Transformación.** Corte a la réplica vectorial de la cadena (ver 4.4), que se eleva. Las fichas de T, E y M se separan y arman el **robot** de `src/componentes/Robot.tsx`. Cada parte lleva su etiqueta: programación · ingeniería · matemáticas. | **«Para crear un robot, por ejemplo, se combinan conocimientos de programación, ingeniería y matemáticas.»** (literal, aprobado) |
| 600–720 | 20–24 s | Las cuatro tarjetas S·T·E·M se juntan en una fila junto al robot. | **«Cada área tiene sus propias carreras, pero muchas trabajan juntas.»** |
| 720–780 | 24–26 s | Pregunta final. | **«¿Qué área te da más curiosidad?»** |
| 780–900 | 26–30 s | **Cierre** (`CierreMescyt`): logo, hashtags y aviso de IA (ver 4.6). Legible ≥ 2 s; funde a azul en los últimos 10 fotogramas. | #CarrerasSTEM #ExploraSTEMRD #MESCyT |

### Tiempos de lectura
- Cada rótulo de letra se lee ≥ 2 s, y toda la sigla queda explicada **antes del segundo 15**. Así se cumple que se entienda sin sonido y antes de la mitad.
- Las frases largas aprobadas tienen 4 s cada una.

---

## 4. Parte A · Construcción en Remotion (Codex)

### 4.1 Dos modos de la misma composición
- **Composición:** id `Capicua-30s` (900 fotogramas, 30 fps, 1080×1920), con la prop `fuente: 'animatica' | 'rodaje'`.
- **`animatica`:** todo vectorial.
  - Mesa en rombo con mantel azul `#243A75` (con textura de papel suave).
  - Fichas 2.5D en SVG/CSS: blancas, con puntos negros, bisel y sombra suave.
  - **Sin manos:** cada ficha entra deslizándose desde el lado de su jugador, con un pequeño golpe de escala al asentarse.
  - Debe quedar **publicable por sí misma** como plan B.
- **`rodaje`:** usa `<OffthreadVideo>` con los clips de la Parte B en las partes 0–480. Encima van los mismos rótulos, chips, aros y leyenda; después siguen la réplica vectorial y el robot.
  - Los fotogramas en que cae cada ficha de la grabación se apuntan en `src/capicua/marcas.ts`, por ejemplo `{ caeS: 131, caeT: 204, … }`. Los overlays se enganchan a esas marcas, no a tiempos fijos.

### 4.2 Leyenda fija
- Tira superior dentro de la zona segura (y ≈ 250–380 px, x 64–940) con 4 chips:
  - «S · Science · Ciencia»
  - «T · Technology · Tecnología»
  - «E · Engineering · Ingeniería»
  - «M · Mathematics · Matemáticas»
- **Activo:** blanco con texto azul. **Inactivo:** borde blanco con texto blanco al 70 %, siempre con contraste ≥ 4,5:1.
- Componente reutilizable `LeyendaSigla`.

### 4.3 Rótulos y chips por jugada
- **Rótulo de letra:** grande (60–72 px Bold), junto al lado de la mesa del jugador y sin tapar la cadena.
- **Chip de carrera** debajo del rótulo.
- **Colores sobre el mantel azul:** blanco (texto azul) o rojo aclarado (texto blanco). **Nunca azul sobre azul.**
- Los aros de las puntas son rojo aclarado con borde blanco.

### 4.4 Réplica vectorial y robot
- La réplica reproduce la cadena final **en la misma posición** que el último cuadro de la grabación.
- **Herramienta de calibración:** prop `calibrar: true`, que muestra el vídeo al 50 % con la réplica encima. Las posiciones de las fichas se guardan en `src/capicua/cadena.ts`, para que el corte grabación → réplica sea invisible.
- **Robot:** reutilizar `src/componentes/Robot.tsx`, el mismo del reel actual, para mantener la coherencia. Las fichas de T, E y M vuelan hasta su parte del robot y se funden con ella:
  - programación → cabeza y pantalla;
  - ingeniería → cuerpo;
  - matemáticas → pecho.

  La ficha de S se queda en la fila de tarjetas. La frase aprobada nombra solo tres áreas.
- **Opcional:** 3D con `@remotion/three`, solo si no complica. La versión 2.5D es suficiente.

### 4.5 Música y efectos
- **Script `herramientas/audio_capicua.py`**, que reutiliza las funciones de síntesis de `herramientas/audio.py`. Sin locución. Master a −15 LUFS y pico real ≤ −2,8 dBTP.
- **Ritmo:** los golpes de ficha marcan el pulso. En `rodaje`, son los golpes reales del sonido directo (ver B.5). En `animatica`, son sintéticos (`impacto` + clic seco).
- **Música:** groove caribeño ligero y luminoso, instrumental.
  - Se vacía en el fotograma 345 (tensión del turno de M).
  - Vuelve con todo en el 420 (capicúa).
  - Hay un `riser` en la transformación del robot y `brillo` + `campana` en el cierre.
- Se une con ffmpeg y se comprueba que el desfase es de 0 ms (ver sección 7 del brief de la serie).

### 4.6 Aviso de IA
- **Esta pieza no lleva imágenes generadas con IA:** las manos son reales y el resto son vectores y el robot ilustrado. Por eso el cierre lleva `avisoIA: false`.
- Si más adelante se añade una imagen de Camila y Elías, pasa a `true` («Imagen creada con IA»).

### 4.7 Tarjetas imprimibles para el rodaje
- **Composiciones `Tarjeta-S`, `Tarjeta-T`, `Tarjeta-E`, `Tarjeta-M`** como fotogramas fijos de 1748×2480 px (A5 a 300 ppp), en formato tarjeta de mesa (dos caras, para doblar por la mitad).
- **Contenido:** letra gigante, y debajo «Science» / «Ciencia» (etc.).
- **Colores:**
  - S y M: fondo claro `#F2F4FA` con letra azul.
  - T y E: fondo azul con letra blanca.
  - Borde rojo de 12 mm, para que se distingan del mantel.
- **Exportar** a `entregables/capicua/tarjetas/` en PNG y en un PDF de 4 páginas.

### 4.8 Estructura sugerida

```
src/capicua/
  contenido.ts
  marcas.ts
  cadena.ts
  Mesa.tsx
  Ficha.tsx
  LeyendaSigla.tsx
  Capicua.tsx
  Tarjeta.tsx
```

- Registrar las composiciones en `src/Root.tsx` dentro de la carpeta `capicua`.
- Si `CierreMescyt` ya existe (lo crea la serie), reutilizarlo; si no, crearlo con la especificación 5.4 de ese brief.

---

## 5. Parte B · Guía de rodaje (equipo humano)

### B.1 Material
- **Mesa** de unos 80×80 cm con **mantel liso azul MESCyT** (cercano a `#243A75`, sin brillo).
- **Dominó doble seis** con fichas blancas y puntos negros, limpio y sin logos.
- **Las 4 tarjetas** S·T·E·M impresas (ver 4.7).
- **Celular o cámara en trípode cenital** (brazo o soporte de techo), a unos 1,2–1,5 m de la mesa.
- **Luz suave difusa** (ventana nublada o softbox) para evitar sombras duras de bombillo.

### B.2 Formato
- **Vídeo vertical 2160×3840**, a 30 fps para la partida y a **60 fps** para el inserto del golpe.
- **Exposición, enfoque y balance de blancos bloqueados.**
- **Encuadre:** mesa girada 45° respecto al cuadro (un rombo). El rombo ocupa el ancho y deja libres franjas arriba y abajo para el texto.
- **Zona derecha:** no poner nada importante en el borde derecho, que es donde va la interfaz de las apps.

### B.3 Manos
- **Cuatro personas adultas**, al menos **dos mujeres**, con tonos de piel diversos.
- **Sin anillos, relojes, uñas llamativas ni logos.** Mangas lisas, blancas o azul marino.
- **La mano de M es de mujer.**
- **Firmar la autorización de uso de imagen de las manos.**

### B.4 Lista de planos

| # | Plano | Notas |
|---|---|---|
| 1 | Inserto del golpe de ficha (60 fps) | Para el gancho. Varias tomas. |
| 2 | Mesa con cadena inicial y tarjetas, sin manos, 5 s | Placa limpia. |
| 3 | Partida completa S → T → E → M según la sección 2 | 1 s de quietud antes y después de cada jugada. Mínimo 3 tomas buenas. |
| 4 | Capicúa + choque de los cuatro puños sobre la cadena | Sin gritos ni gestos de pareja ganadora. |
| 5 | Cadena final quieta, sin manos, 5 s | **Imprescindible** para calibrar la réplica vectorial. |

### B.5 Sonido directo
- Grabar los **golpes de ficha** sobre el mantel en una pista aparte (10–15 golpes) para usarlos como efectos y ritmo.

### B.6 Entrega de material
- Copiar los clips a `video-siglas-stem/public/capicua/` (`golpe_60fps.mp4`, `placa.mp4`, `partida_tomaN.mp4`, `capicua.mp4`, `cadena_final.mp4`) y los golpes en `audio/capicua/golpes.wav`.
- Indicar cuál es la mejor toma.

---

## 6. Entregables (Codex)

En `entregables/capicua/`:
1. `Capicua_animatica_9x16_30s.mp4`: versión vectorial completa, publicable como plan B.
2. `Capicua_9x16_30s.mp4`: versión con la grabación, cuando llegue el material.
3. `Capicua_audio.wav`.
4. `Capicua_guion.md`: guion con tiempos reales y lista de líneas RA.
5. `Capicua_hoja.png`: hoja de contacto con los fotogramas 30, 90, 160, 240, 310, 390, 450, 540, 660, 750 y 840.
6. `tarjetas/`: las 4 tarjetas en PNG y en PDF.

**Verificación:** igual que la sección 9 del brief de la serie. Además, comprobar que la sigla completa se puede leer en la hoja de contacto antes del fotograma 450, y que el corte grabación → réplica no salta, revisándolo con `calibrar`.

---

## 7. Pendiente de validar antes de publicar

1. **Reglas y coreografía:** que dos o tres jugadores experimentados confirmen la jugada de la sección 2, el sentido de turno y el gesto final.
2. **Copy RA:**
   - «¿Quién cierra esta mano?»
   - «Sin matemáticas no hay capicúa.»
   - «¡Capicúa!»
3. **Carreras elegidas para los chips:** Biología, Desarrollo de software, Ingeniería civil, Estadística. Todas están aprobadas; solo hay que confirmar la selección.
4. **Robot:** que el MESCyT confirme que el robot ilustrado del reel actual sirve para esta pieza.
