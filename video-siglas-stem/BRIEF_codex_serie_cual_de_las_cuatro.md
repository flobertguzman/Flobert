# Brief para Codex — Serie «¿Cuál de las cuatro?» · Episodio 1: «El celular»

Campaña **Aceleradores STEM · MESCyT** (Ministerio de Educación Superior, Ciencia y Tecnología, República Dominicana).
Este documento es autocontenido. Con él puedes construir el episodio dentro del proyecto Remotion que ya existe en este repositorio.

---

## 1. Qué hay que hacer (resumen)

1. Crear en Remotion un reel vertical de **20 s** (1080×1920, 30 fps, **600 fotogramas**): el episodio 1 de una serie corta.
2. Construir sus piezas como **componentes reutilizables**, porque la serie tendrá más episodios con otros objetos:
   - bloque de cuatro botones S·T·E·M;
   - objeto central;
   - justificaciones;
   - cierre MESCyT.
3. Generar música y efectos con código (Python + numpy + ffmpeg). **Sin locución.**
4. Renderizar, unir audio y video con ffmpeg, verificar y dejar los entregables (sección 9).

**No modificar** el reel que ya existe (composición `STEM-siglas` y todo lo que usa). Todo lo nuevo va en archivos nuevos.

---

## 2. Por qué este video y no otro

El reel actual (`STEM-siglas`, 60 s, collage editorial) explica bien la sigla, pero es una clase con mucho texto y sin historia. Tras evaluar 15 ideas, se eligió como primera prueba, de bajo costo, el formato concurso **«¿Cuál de las cuatro?»**:

- Se muestra un objeto cotidiano y se pregunta de qué área STEM es. Se encienden los cuatro botones, uno a uno, cada uno con una justificación corta. La respuesta siempre es **«las cuatro»**.
- Los cuatro botones con su palabra en inglés y su traducción **están en pantalla todo el episodio**. Ese es el bloque que explica la sigla.
- La idea de que «las áreas trabajan juntas» llega como remate, no como explicación.
- Este episodio se comparará con el reel actual en retención a los 3 s, porcentaje medio visto, guardados, compartidos y comentarios.

---

## 3. Punto de partida en el repositorio

- **Repositorio:** `flobertguzman/Flobert`. **Proyecto:** carpeta `video-siglas-stem/`. Rama de partida: `claude/lee-esto-h6zzux`. Trabaja en una rama nueva, por ejemplo `codex/serie-cual-e01`.
- **Stack:** Remotion 4.0.529, React 19, TypeScript. Python 3 con numpy y ffmpeg para el audio.

### Comandos

```bash
cd video-siglas-stem
npm install
npm run dev                       # Remotion Studio
npx tsc --noEmit                  # verificación de tipos
node herramientas/muestras.mjs 30 120 300   # fotogramas sueltos de la composición STEM-siglas (adáptalo a la nueva)
python3 herramientas/hoja.py 5    # hoja de contacto con out/muestras
```

**Navegador para renderizar:** si Remotion no puede descargar su Chrome (sin red o con un 403), pásale uno local:

```bash
npx remotion render <ID> out/x.mp4 --browser-executable=/ruta/a/chrome
```

En `herramientas/render_todo.sh` está el patrón con la variable `NAVEGADOR`.

### Archivos y recursos que hay que reutilizar

| Qué | Dónde |
|---|---|
| Colores, márgenes, curvas (`C`, `X`, `salida`, `entrada`, `suave`, `rampa`, `mezcla`, `FPS`, `ANCHO`, `ALTO`) | `src/marca.ts` |
| Fuentes Hurme Geometric Sans 4 y Caveat, cargadas en local (`FONT`, `SCRIPT`) | `src/fonts.ts`, `public/fonts/` |
| Piezas de collage: `Papel`, `Trama`, `Sticker` (con `STICKERS`), `Sello`, `Tag` (admite `borde`), `Trazo`, `Titular`, `Camara`, `SOMBRA_SUAVE` | `src/componentes/collage.tsx` |
| Mundos visuales por área, que se usan como fondo de los botones | `src/componentes/mundos.tsx` (`MundoCiencia`, `MundoTecnologia`, `MundoIngenieria`, `MundoMatematicas`) |
| Logo oficial vertical, a color, recortado (viewBox 732×607) | `public/logo_mescyt_vertical.svg` |
| Camila y Elías como stickers con borde blanco (imágenes aprobadas) | `public/stickers/pareja_senalando.png` (896×1083), `camila_vr.png` (797×993), `elias_calculadora.png` (675×1107) |
| Textura de papel | `public/papel.jpg` |
| Síntesis de audio: `impacto`, `whoosh`, `pop`, `campana`, `brillo`, `riser`, `palmada`, `musica`, `masterizar`, `sumar`, `escribir_wav` | `herramientas/audio.py` |
| Unir video y audio | `herramientas/entregables.sh` (patrón ffmpeg) |
| Registro de composiciones | `src/Root.tsx` |

---

## 4. Guion fotograma a fotograma (600 fotogramas = 20 s)

**«RA»** = copy nuevo que **requiere aprobación** del MESCyT. El texto sin marca ya está aprobado (sección 6).

| Fotogramas | Tiempo | Imagen / animación | Texto en pantalla |
|---|---|---|---|
| 0–45 | 0–1,5 s | **Gancho.** Fondo azul MESCyT. Un celular vectorial cae al centro sobre un pedestal y gira despacio. A los 8 fotogramas, abajo, aparecen los **cuatro botones apagados** (bloque sigla). Debe leerse desde el primer segundo. | Titular arriba: **«¿De qué área es tu celular?»** (RA) |
| 45–90 | 1,5–3 s | Cuenta atrás 3-2-1 en un anillo que se vacía alrededor del celular, como invitación a pausar y adivinar. Los botones laten suavemente. | «¿S, T, E o M?» (RA, opcional) |
| 90–150 | 3–5 s | Se enciende **S**: el botón toma su color, su mundo aparece dentro y suena un «ding». Una línea guía sale del botón a la **batería** del celular, que se resalta. | Justificación S (RA) + chip de carrera |
| 150–210 | 5–7 s | Se enciende **T**. La línea va a la **pantalla / apps**. | Justificación T (RA) + chip |
| 210–270 | 7–9 s | Se enciende **E**. La línea va a la **placa de circuitos** (el celular se abre en vista explosionada simple, sin cifras). | Justificación E (RA) + chip |
| 270–330 | 9–11 s | Se enciende **M**. La línea va a la **cámara / el mapa**. | Justificación M (RA) + chip |
| 330–390 | 11–13 s | Los cuatro encendidos a la vez: doble «ding», un sello grande que cae y chispas. Entra el sticker `pareja_senalando` desde abajo. | Sello: **«¡Las cuatro!»** (RA) |
| 390–480 | 13–16 s | Las justificaciones se recogen. El titular se escribe palabra a palabra con `Titular`. | **«Cada área tiene sus propias carreras, pero muchas trabajan juntas.»** |
| 480–525 | 16–17,5 s | Pregunta final. La palabra «curiosidad» va en Caveat, rotada −4°, en rojo aclarado. | **«¿Qué área te da más curiosidad?»** |
| 525–600 | 17,5–20 s | **Cierre** sobre fondo claro (sección 5.4). Legible **≥ 2 s** (desde el fotograma 530). Funde a azul en los fotogramas 590–600 para que empalme con el inicio. | Logo + #CarrerasSTEM #ExploraSTEMRD #MESCyT + aviso de IA |

### Justificaciones del episodio 1 (RA, validar con un docente; sin números)

| Botón | Línea guía apunta a | Justificación (3–5 palabras) | Chip de carrera (aprobada) |
|---|---|---|---|
| S · Science · Ciencia | batería | «La batería: química y física» | Química · Física |
| T · Technology · Tecnología | pantalla / apps | «Las apps: software» | Desarrollo de software |
| E · Engineering · Ingeniería | placa de circuitos | «Los circuitos: diseño eléctrico» | Ingeniería eléctrica |
| M · Mathematics · Matemáticas | cámara / mapa | «Fotos y mapas: cálculos» | Matemáticas · Estadística |

Todo el texto debe salir de **un solo archivo de contenido**, por ejemplo `src/serie/contenido.ts`. Cada línea lleva una marca `ra: true/false`, para que el cliente cambie el texto sin tocar la animación y para listar fácilmente lo que falta aprobar.

---

## 5. Dirección de arte

### 5.1 Marca
- **Colores** (de `src/marca.ts`):
  - azul `#243A75`;
  - rojo del logo `#DA232A`, solo sobre fondo claro;
  - rojo aclarado `#FF5A5F`, sobre azul;
  - fondo azul `#1B3C8B` → `#0E1D4D`;
  - blanco;
  - claro de papel `#F2F4FA`.
- **Tipografía:** Hurme Bold/Black en titulares, con la palabra clave en Black e interletrado negativo. **Caveat solo en una palabra por pieza** («curiosidad»).
- **Estilo:** collage editorial limpio, igual que el reel actual. Sombras **suaves** (`SOMBRA_SUAVE`), nunca sombras paralelas duras. Textura de papel y trama de puntos discreta.

### 5.2 Botones S·T·E·M (el «bloque sigla»)
- Una cuadrícula de 2×2 en la mitad inferior, dentro de la zona segura (5.5). Cada botón tiene la letra grande y debajo dos líneas: «Science» y «Ciencia».
- **Apagado:** blanco con 40 % de opacidad sobre el azul, letra azul marino y borde blanco.
- **Encendido:**
  - S y M: su mundo claro detrás (`MundoCiencia`, `MundoMatematicas`), con la letra en azul.
  - T y E: su mundo oscuro detrás (`MundoTecnologia`, `MundoIngenieria`), con la letra en blanco.
  - Todos: borde blanco de 5 px y un leve salto de escala (curva `salida`, sin rebotes).
- **El trío letra–inglés–español** debe leerse limpio, sin nada encima, al menos 2 s y antes de la mitad del video. Con los botones visibles desde el fotograma 8, se cumple.
- Componente reutilizable, por ejemplo `BloqueSigla` / `BotonArea`, con la prop `encendido` (progreso 0–1).

### 5.3 Objeto central
- Celular **vectorial en SVG/CSS**, dibujado en código. **No usar imagen generada con IA.**
- Debe tener zonas identificables (batería, pantalla, placa, cámara) para que las líneas guía apunten a ellas.
- Componente con una interfaz común para los próximos objetos (tapa de vitilla, chocolate, bocina): `ObjetoEpisodio` con anclas `{ s, t, e, m }` en coordenadas.

### 5.4 Cierre MESCyT (componente reutilizable `CierreMescyt`)
- Fondo claro `#F2F4FA` con papel y trama.
- Logo `public/logo_mescyt_vertical.svg` a 600–700 px de ancho.
- Barra roja corta y hashtags en azul, con **#ExploraSTEMRD en rojo `#DA232A`**.
- Al final funde a azul.
- **Aviso de IA:** el brief original del cliente exige «Imagen creada con IA» en el cierre, porque Camila y Elías están generados con IA. En el último reel se quitó a pedido del usuario y la decisión está **pendiente de confirmar con el MESCyT**.
  - Implementarlo como prop `avisoIA` (por defecto `true`, texto «Imagen creada con IA», 30 px, legible).
  - Si el episodio no usa imágenes de Camila y Elías, puede quedar en `false`.

### 5.5 Zonas seguras (interfaz de Reels / TikTok / Shorts)
- Texto e información clave dentro de **x 64–940 px** (la columna derecha queda para los botones de la app) y **y 250–1580 px** (la parte de arriba queda para las pestañas y la de abajo para la descripción).
- Ningún texto puede quedar tapado por los stickers.

### 5.6 Reglas de contraste (aprendidas en el reel anterior; obligatorias)
- **Nunca azul sobre azul ni rojo sobre rojo.** Aplica a etiquetas, chips, botones, chispas o «brillos» y a cualquier elemento sobre un fondo de su mismo tono.
  - Sobre azul: blanco (texto azul) o rojo aclarado (texto blanco).
  - Sobre claro: azul o rojo (texto blanco).
- Si un elemento cruza fondos que cambian (azul → claro → rojo), lleva **borde blanco de 3 px** (prop `borde` de `Tag`).
- **Texto pequeño (< 40 px):** relación de contraste ≥ 4,5:1. El blanco sobre `#FF5A5F` (≈3:1) solo se usa en texto grande (≥ 48 px Bold).
- **Si un fondo cambia con un fundido, el cambio termina antes de que entre el texto encima** (adelanto de 8 fotogramas).

### 5.7 Movimiento
- Entradas con la curva `salida` (frena suave al llegar) y salidas con `entrada`. Sin rebotes ni sacudidas. La cámara solo deriva despacio (`Camara`).
- Ritmo: cada justificación tiene 2 s legibles, con entrada en 10–14 fotogramas.

---

## 6. Texto aprobado (no cambiar ni añadir datos)

- STEM viene de las palabras en inglés Science, Technology, Engineering y Mathematics. En español: ciencia, tecnología, ingeniería y matemáticas.
- «Cada área tiene sus propias carreras, pero muchas trabajan juntas.»
- «Para crear un robot, por ejemplo, se combinan conocimientos de programación, ingeniería y matemáticas.» No se usa en este episodio; si se usa en otro, va **literal y con tres áreas**.
- Carreras aprobadas:
  - Ciencia → biología, química, física.
  - Tecnología → informática, desarrollo de software.
  - Ingeniería → civil, eléctrica, mecánica, industrial.
  - Matemáticas → matemáticas, estadística.
- «¿Qué área te da más curiosidad?»

**Prohibido:** cifras, porcentajes, gráficas con valores en los ejes y datos técnicos que no estén aquí. Las interfaces del celular, si se dibujan, muestran palabras o íconos, nunca números. Las apps se dibujan genéricas, sin marcas.

---

## 7. Audio (sin locución)

1. Script nuevo, por ejemplo `herramientas/audio_serie.py`, que reutilice las funciones de síntesis de `herramientas/audio.py` importándolas o copiándolas. 20 s, 48 kHz.
2. **Música:** jingle de concurso luminoso, de unos 110–120 BPM, sintetizado con las mismas técnicas que `musica()`. La pista se vacía en la cuenta atrás y vuelve con el primer botón.
3. **Efectos:**
   - tic-tac en la cuenta atrás (fotogramas 45–90);
   - un «ding» por botón (`campana`, con un tono distinto para cada letra);
   - doble ding + `impacto` en «¡Las cuatro!»;
   - `whoosh` al entrar el sticker;
   - `brillo` + `campana` en el cierre.
4. **Master:** −15 LUFS integrados y pico real ≤ −2,8 dBTP (usar `masterizar`). Salida: `entregables/serie-cual/E01_audio.wav`.
5. **Unir con ffmpeg, no con Remotion**, para evitar el retraso de ~42,7 ms del AAC de Remotion:

   ```bash
   ffmpeg -i out/E01.mp4 -i entregables/serie-cual/E01_audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 -t 20 -movflags +faststart entregables/serie-cual/E01_celular_9x16_20s.mp4
   ```

6. **Comprobar el desfase:** correlación cruzada entre la pista del MP4 y el WAV. Debe dar 0 ms.

---

## 8. Detalles técnicos y trampas conocidas

- **Fuente:** aplicar `fontFamily` (FONT de `src/fonts.ts`) en el `AbsoluteFill` raíz. Si no, Hurme no se aplica.
- **Letras con `background-clip: text` y `line-height` < 1:** recortan la parte alta del glifo. Usar `LetraGigante` de `collage.tsx`, que ya compensa con relleno, o añadir relleno vertical.
- **Titulares con tildes y máscara** (`overflow: hidden`): necesitan relleno arriba. `Titular` ya lo trae.
- **`Cinta`:** se rota alrededor de su extremo (su `transform-origin`), no de su centro. Si se usa, comprobar su posición real con fotogramas sueltos.
- **Color al renderizar:** `--codec=h264 --crf=15 --color-space=bt709`. Sin la última opción, sale `yuvj420p` en rango completo.
- **Registro:** la composición nueva va en `src/Root.tsx`, en una carpeta `serie`, con un id como `Serie-E01-celular` (600 fotogramas, 30 fps, 1080×1920).
- **Estructura sugerida:**
  - `src/serie/contenido.ts`
  - `src/serie/BloqueSigla.tsx`
  - `src/serie/Celular.tsx`
  - `src/serie/CierreMescyt.tsx`
  - `src/serie/E01Celular.tsx`
  - `src/serie/tiempos.ts` (los fotogramas de la sección 4 como constantes)
- **Scripts de npm:** `render:e01` y `audio:e01`.

---

## 9. Entregables y verificación

### Entregables en `entregables/serie-cual/`
1. `E01_celular_9x16_20s.mp4`: H.264 (yuv420p, bt709), 1080×1920, 30 fps, AAC estéreo 48 kHz, 20,0 s.
2. `E01_audio.wav`: mezcla final (música y efectos).
3. `E01_guion.md`: guion con tiempos reales y la **lista de líneas RA pendientes de aprobación**.
4. `E01_hoja.png`: hoja de contacto con los fotogramas 20, 70, 120, 180, 240, 300, 360, 440, 500 y 560.

### Verificación antes de entregar
- `npx tsc --noEmit` sin errores.
- Revisar la hoja de contacto contra las reglas de contraste (5.6), las zonas seguras (5.5) y que no haya texto tapado.
- **Prueba sin sonido:** con solo la hoja de contacto, ¿se puede decir qué significa cada letra en inglés y en español? Si no, corregir.
- `ffprobe` del MP4: dimensiones, fps, duración y pix_fmt.
- Loudness con `ffmpeg -af ebur128=peak=true`: unos −15 LUFS y pico real ≤ −2,8 dBTP antes del AAC.
- Desfase de audio de 0 ms.
- El cierre es legible ≥ 2 s.
- Actualizar `README.md` con una sección «Serie ¿Cuál de las cuatro?»: cómo se renderiza y cómo se crea un episodio nuevo.

---

## 10. Fuera de alcance

- No generar imágenes ni video con IA. Todo se dibuja en código o sale de los recursos aprobados del repositorio.
- No locución ni subtítulos de voz: es un video de texto + música.
- No modificar el reel `STEM-siglas` ni sus entregables.
- No publicar en redes ni crear pull requests sin que se pida.

---

## Anexo A — Próximos episodios (no ejecutar ahora)

Cada episodio cambia el objeto central, sus anclas y las 4 justificaciones (RA). Todo lo demás se reutiliza.

| Episodio | Objeto | Idea de cada botón (RA, validar) |
|---|---|---|
| E02 | Tapa de vitilla | S: el giro y el aire (física) · T: la cámara lenta del celular · E: una lanzadora diseñada · M: la curva se puede medir (sin valores) |
| E03 | Barra de chocolate (cacao dominicano) | S: biología y química del grano · T: sensores de humedad · E: el secadero y la fábrica · M: estadística de la cosecha (sin cifras) |
| E04 | Bocina | S: el sonido es una onda · T: software de música · E: imán y bobina (ingeniería eléctrica) · M: ritmo y compás |

## Anexo B — Otras piezas recomendadas (no ejecutar ahora)

- **«Capicúa»** (30 s): una partida de dominó grabada en cenital con manos reales. Cada jugador tiene una tarjeta grande S/T/E/M. Las fichas reales llevan sobreimpresa una carrera aprobada al caer. La capicúa final la hace una mano de mujer, sin pareja ganadora. La cadena pasa a una réplica 3D y forma el robot con la frase literal de tres áreas. Requiere grabación y validar las reglas con jugadores.
- **«El cuaderno»** (30 s): una página de cuaderno de bachillerato con «¿Y tengo que escoger una sola?» (RA). Los garabatos se convierten en objetos de cada área con sus carreras y se responde con la frase aprobada. Solo texto y música; Camila solo en imágenes aprobadas.
