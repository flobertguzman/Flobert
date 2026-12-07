# Reel «¿Qué son las carreras STEM?» — Aceleradores STEM · MESCyT

Reel vertical de **60 s** (1080×1920, 9:16, 30 fps) hecho con Remotion a partir de `BRIEF.md`.
**Versión 4 (la actual):** es la versión 2 (collage editorial, sin banda de fondo) llevada a 1 minuto.
- STEM está en pantalla durante toda la apertura.
- Sombras suaves en lugar de paralelas.
- Entradas con curvas suaves y transiciones más largas.

Se usan los recursos nuevos: Camila con gafas RV, Elías con calculadora y la pareja señalando, más las frases nuevas de locución.
Las versiones 1, 2 y 3 se conservan en `src/v1|v2|v3` y en `entregables/version-1|2|3`.

## Entregables (`entregables/`)

| Archivo | Qué es |
|---|---|
| `STEM_siglas_9x16_60s.mp4` | Reel final: H.264 (bt709) + AAC estéreo, subtítulos quemados |
| `STEM_siglas_9x16_60s_sin-subtitulos.mp4` | El mismo reel sin subtítulos, para edición |
| `guion_final.md` | Guion con los tiempos reales de cada escena y de la locución |
| `guion_tiempos.srt` | Subtítulos por bloque |
| `locucion_60s.wav` | Voz sola, ya colocada en su sitio (48 kHz, 24 bits) |
| `musica_y_efectos_60s.wav` | Música + efectos sin voz |
| `mezcla_60s.wav` | Mezcla final que llevan los MP4 (−15 LUFS, pico real −2,8 dBTP) |
| `version-1/`, `version-2/`, `version-3/` | MP4 de las versiones anteriores (v1 y v2 de 30 s, v3 de 60 s con banda) |

## Estructura del proyecto

```
src/
  marca.ts          colores, márgenes y curvas de animación (línea gráfica del brief, sección 4)
  tiempos.ts        escenas del reel de 60 s + `palabra()`: fotograma exacto en que la voz dice cada palabra
  fonts.ts          Hurme Geometric Sans 4 + Caveat Bold desde public/
  stickers/         Camila (RV), Elías (calculadora) y la pareja señalando, con borde blanco
  fotos/            una foto por área (ADN, código, puente, gráficas) para pegarla con cinta
  papel.jpg         textura de papel
  personas/         los mismos recortes sin borde (usados por la v3)
assets/recortes_nuevos/   recortes originales entregados
audio/voz_original/       las 12 frases de la locución tal como salieron de ElevenLabs
herramientas/
  preparar_assets.py  genera stickers, fotos por área, papel y recortes sin borde
  audio.py            locución, efectos, música, mezcla y tiempos de subtítulos
  render_todo.sh      renderiza la versión limpia y la de subtítulos (solo imagen)
  entregables.sh      une cada render con la mezcla y deja los MP4 en entregables/
  muestras.mjs        renderiza fotogramas sueltos para revisar

## Cómo reproducirlo

```bash
npm install
python3 herramientas/preparar_assets.py         # solo si cambian los recortes originales
npm run audio                                   # entregables/*.wav + src/datos/subtitulos.json
bash herramientas/render_todo.sh                # out/limpio.mp4 y out/subtitulos.mp4 (≈ 8–9 min)
bash herramientas/entregables.sh                # MP4 finales con audio
npm run dev                                     # Remotion Studio para revisar
```

Si Remotion no puede descargar su Chrome, se le pasa uno local con
`NAVEGADOR=/ruta/a/chrome bash herramientas/render_todo.sh`.

El audio se une con ffmpeg, no con Remotion, así que no hay el retraso de ~42,7 ms del AAC que menciona el brief.
Se comprobó comparando la pista del MP4 con la mezcla WAV: 0 ms de desfase.

## Serie «¿Cuál de las cuatro?» · episodio «El celular» (toma continua con Seedance 2.5)

La imagen del episodio se genera en Higgsfield con **Seedance 2.5** (modo `omni_reference`) a partir de los siete
cuadros del storyboard: cada tramo usa un cuadro como `start_image` y el siguiente como `end_image`, así el final
de un tramo es el inicio del otro y el conjunto queda como un solo plano secuencia, sin cortes.

| Tramo | De → a | Archivo |
|---|---|---|
| 1 | gancho → cuenta atrás | `entregables/serie-cual/seedance/tramos/tramo_1_2.mp4` |
| 2 | cuenta atrás → S (batería) | `tramo_2_3.mp4` |
| 3 | S → T (pantalla y apps) | `tramo_3_4.mp4` |
| 4 | T → E (despiece y placa) | `tramo_4_5.mp4` |
| 5 | E → M (cámara y malla) | `tramo_5_6.mp4` |
| 6 | M → plano final | `tramo_6_7.mp4` |

```bash
# une los tramos en la toma continua (fundido de 0,17 s en cada empalme, 30 fps)
python3 herramientas/une_tramos.py salida.mp4 entregables/serie-cual/seedance/tramos/tramo_*.mp4
```

Notas para repetir un tramo:
- 4 s a 720p cuestan 28 créditos (5 s, 35). Cada trabajo tarda entre 5 y 8 minutos.
- En el prompt hay que pedir siempre «generic unbranded smartphone … no logo, no emblem, no fruit symbol»:
  si no, al girar el celular aparece el logo de una marca.
- El cuadro 6 original traía una marca con forma de logo bajo la malla y el cuadro 7 incluye a Camila y Elías;
  para animar se usan las versiones limpias `sb6_limpio.jpg` y `sb7_limpio.jpg` (ellos se montan al final).
- El prompt no debe contradecir al cuadro final (pedir «macro» hizo que un tramo no terminara en su cuadro).

Texto, botones S·T·E·M, cierre y audio van en Remotion.

### Montaje final (Remotion + speed ramping + música)

```bash
# 1. fuente: los seis tramos + el tramo final que prolonga el último plano, a 24 fps nativos
python3 herramientas/une_tramos.py out/seedance/toma24.mp4 entregables/serie-cual/seedance/tramos/tramo_*.mp4 out/seedance/tramo_final_ext.mp4 --fps 24
# 2. speed ramping sincronizado con la música (curva en src/serie/e01_tiempos.json)
python3 -I herramientas/rampa.py out/seedance/toma24.mp4 public/serie/e01_rampa.mp4
# 3. banda sonora: música + efectos en cada golpe → public/serie/e01_audio.wav (−15 LUFS)
python3 -I herramientas/audio_e01.py
# 4. render (composición «Serie-E01-celular-16x9»)
npx remotion render Serie-E01-celular-16x9 out/e01/E01_celular_16x9.mp4 --codec=h264 --crf=16 --color-space=bt709 \
  --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
```

- `src/serie/e01_tiempos.json` es la única fuente de tiempos: los pares `rampa` dicen qué segundo de la toma se
  ve en cada segundo del video, y los `eventos` caen en los golpes de la música (0,615 · 5,433 · 10,24 · 15,116 s).
  Si cambia la música, se ajustan aquí y se vuelven a correr los pasos 2–4.
- Todo el texto está en `src/serie/contenido.ts` (`ra: true` = falta aprobación del MESCyT).
- La música es de ElevenLabs Music v2.5 (generada en Higgsfield, 132 BPM); los efectos se sintetizan con
  `herramientas/audio.py`.

### Escena 3D en Blender (descartada para la imagen final)

Se conserva como referencia de movimiento. No se usa en el video final: el acabado no alcanzaba al storyboard.


Las tomas 3D del episodio se generan con un solo script, `blender/escena_celular.py`, que construye toda la
escena (celular despiezable, cinta de vidrio, bloque, luces) y la anima. No hay archivos `.blend` que mantener.

| Plano | Tiempo | Qué pasa |
|---|---|---|
| `gancho` | 0–1,5 s | El celular cae girando sobre el bloque |
| `cuenta` | 1,5–3 s | Órbita en picado; el anillo de cuenta atrás se vacía |
| `s` | 3–5 s | El celular se abre de golpe y se enciende la batería |
| `t` | 5–7 s | Contrapicado; la pantalla se enciende y aparecen las apps |
| `e` | 7–9 s | Despiece en abanico; las pistas de la placa se dibujan |
| `m` | 9–11 s | Macro de la cámara trasera; la malla sale de la lente |
| `cuatro` | 11–17,5 s | Todo encendido, el celular se cierra y la cámara se abre para Camila y Elías |

```bash
# fotograma fijo de un plano (acabado final)
blender -b -P blender/escena_celular.py -- --plano e --formato 16x9 --muestras 768 --gpu --salida out/blender/e.png
# un fotograma suelto de la toma animada
blender -b -P blender/escena_celular.py -- --plano s --cuadro 20 --muestras 32 --escala 40 --salida out/blender/s_20.png
# previsualización de una toma (15 fps, media resolución)
blender -b -P blender/escena_celular.py -- --plano s --anim --video --paso 2 --muestras 64 --escala 50 --gpu --salida out/blender/s.mp4
# toma final como secuencia PNG (30 fps): out/blender/anim/s_0000.png …
blender -b -P blender/escena_celular.py -- --plano s --anim --muestras 512 --gpu --salida out/blender/anim/
```

`--formato 9x16` usa las mismas tomas con la cámara más lejos. Los recorridos de cámara y la acción de cada plano
están en la función `estado()`; las duraciones, en `DUR`. Texto, botones S·T·E·M, cierre y audio van en Remotion;
Camila y Elías se montan al final. Las pruebas de acabado están en `entregables/serie-cual/lookdev/`.

## Cambios habituales

- **Llega la línea gráfica del cliente:** colores en `src/marca.ts` y tipografías en `src/fonts.ts`.
- **Otra voz:** reemplazar los MP3 de `audio/voz_original/` con los mismos nombres y correr `npm run audio`. Las animaciones buscan cada palabra en `subtitulos.json`, así que se resincronizan solas. Si una frase cambia mucho de duración, mover su inicio en `FRASES` (`audio.py`) y, si hace falta, los cortes en `src/tiempos.ts` y `CORTES` (`audio.py`).
- **Ajustar una letra (posiciones, persona, foto):** `LETRAS` en `src/escenas/V2Letra.tsx`.
- **Imagen del robot generada con IA:** sustituir `<Robot>` en `V6Robot.tsx` por un `<Img>`.

## Decisiones y pendientes

- **Duración y contenido:** el reel pasa a 60 s. Para darle peso a «¿Qué son las carreras STEM?» se suman el título, la descripción y los ejemplos del carrusel «¿Qué son las carreras STEM?» (texto ya aprobado). No hay datos nuevos.
- **Voz:** «Vivi» (ElevenLabs, español latinoamericano). Se generaron 4 frases nuevas con la misma voz. No hay voz dominicana en la cuenta.
- **Banda:** no se usa de fondo (decisión de la v2). Solo aparecen fotos por área tomadas de sus zonas, pegadas con cinta.
- **Cierre:** fondo claro con el logo oficial vertical (`public/logo_mescyt_vertical.svg`, recortado a su contenido). No lleva el aviso «Imagen creada con IA».
- **Voz de la M:** la letra se genera con el texto «Eme» para que la voz diga «eme» y no «emi». El subtítulo sigue mostrando «M».
- **Referencias de Instagram:** la red del entorno bloquea instagram.com, así que no se pudieron ver.
- **Línea gráfica del cliente:** pendiente.
- **Versión 1:1:** no se hizo (opcional en el brief).

## «¿Qué son las carreras STEM?» 16:9 · trabajar en local

Todo lo necesario está en el repositorio: los tramos de Seedance, la música (`audio/musica/`), la voz, los logos
(`public/logos/`), el fondo con la rampa ya hecha (`public/serie/qs_rampa.mp4`) y la mezcla (`public/serie/qs_audio.wav`).
Solo hace falta generar de nuevo `out/`, que no se sube (son archivos intermedios).

**Requisitos:** Git, Node.js 20 o más nuevo, Python 3.10 o más nuevo con `numpy` y `Pillow`, y ffmpeg.

```bash
git clone https://github.com/flobertguzman/Flobert.git
cd Flobert
git checkout claude/lee-esto-h6zzux
cd video-siglas-stem
npm install
python3 -m pip install numpy Pillow

npm run dev                                             # Remotion Studio: composición «Que-son-STEM-16x9»
npx remotion render Que-son-STEM-16x9 out/qs.mp4 --crf 18   # video final (≈ 2 min)
```

Para cambiar algo:

| Qué | Dónde | Después |
|---|---|---|
| Textos | `src/serie/qs_contenido.ts` | se ve al momento en Studio |
| Logos del cierre | `herramientas/logos_cierre.py CARPETA_DE_LOGOS` | escribe `public/logos/` |
| Efectos y mezcla | `herramientas/audio_qs.py` | `python3 -I herramientas/audio_qs.py` |
| Velocidad de la toma | `rampa` en `src/serie/qs_tiempos.json` | ver abajo |

```bash
# solo si cambian los tramos o la rampa
python3 herramientas/une_tramos.py out/qs/toma.mp4 entregables/que-son-stem/seedance/tramos/tramo_{1_2,2_3,3_4,4_5,5_6,6_7,7_8}.mp4 --fps 24
python3 -I herramientas/rampa.py out/qs/toma.mp4 public/serie/qs_rampa.mp4 src/serie/qs_tiempos.json
```
