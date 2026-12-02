# Prompt: video de presentación de un paper (HyperFrames + Kokoro + Playwright + Figma)

Copia todo lo que está debajo de la línea en una conversación nueva con Claude Code y rellena lo que va entre `<…>`.

---

Quiero hacer el video de presentación de un paper para una conferencia. Trabaja en `<ruta>/Video/`; el contenido del paper (LaTeX, figuras, PDF) está en `<ruta del paper>`.

## Datos del paper y del video

| Campo | Valor |
|---|---|
| Título | `<título exacto del paper>` |
| Conferencia | `<venue y año>` (pon "· FULL PAPER", "· SHORT PAPER", etc. si aplica) |
| Anónimo | `<sí/no>`. Si es sí: **ningún** autor, afiliación, logo, URL de repositorio ni texto del tipo "anonymous"; simplemente no se pone nada |
| Duración objetivo | `<p. ej. 3–4 min>`; límite de tamaño si lo hay: `<p. ej. 50 MB>` |
| Idioma de voz y subtítulos | `<inglés>`; sin música de fondo |
| Voz | `<am_michael / bm_george / am_adam (hombre) · bf_emma / af_heart (mujer)>` a `<1.1×>` |
| Sistemas a grabar | `<nombre → URL local, usuario, caso/documento y lo que debe mostrarse>` |
| Figuras del paper a usar | `<nodos de Figma o PDFs en figures/>` |
| Archivo Figma | `<URL de la página donde se diseña el storyboard>` |

Las credenciales te las doy en el chat; úsalas solo como variables de entorno al llamar a `login.mjs`, nunca las escribas en archivos.

## Estructura del video

Sigue la estructura del paper, no inventes otra:

1. **Título.**
2. **Motivación**: la tarea, el problema y el vacío.
3. **Pregunta / contribución**: incluye los design goals si los hay.
4. **Diseño o método**: figura principal del paper.
5. **Demo de cada sistema**, con zoom a lo importante.
6. **Estudio y resultados**: las figuras del paper idénticas, solo centradas o agrandadas.
7. **Cierre**: una frase que resuma el paper.

Usa siempre la terminología del paper. Comprueba cada número que se diga o se muestre contra el texto o las tablas del paper. Si el caso que se graba en una demo no es el mismo que usa el paper, la narración no debe decir que lo es.

## Herramientas

Si algo no está instalado, instálalo. Antes de cualquier comando: `source env.sh`.

| Herramienta | Para qué sirve | Dónde / cómo |
|---|---|---|
| Conda env `hfvideo` | Node ≥ 22.19 (lo pide HyperFrames), Python 3.11, ffmpeg/ffprobe, kokoro-onnx, soundfile, Pillow | `$CONDA_ROOT/envs/hfvideo`; lo activa `env.sh` |
| `env.sh` | Pone el env en el PATH, apaga la telemetría (`HYPERFRAMES_NO_TELEMETRY=1`, `DO_NOT_TRACK=1`), apunta `HYPERFRAMES_PYTHON` al env y define URLs y casos de las demos | `source env.sh` en cada terminal |
| HyperFrames (npm, versión fija en `package.json`) | Componer el video en HTML + GSAP y renderizarlo a MP4; también da TTS, transcripción, check, snapshot y preview | `npx hyperframes …` dentro de `compose/` |
| Skills de HyperFrames | Guía para Claude: contrato de composición, subtítulos, movimiento, revisión | `~/.claude/skills/hyperframes*`; lee `/hyperframes` antes de componer |
| Kokoro-82M | Voz sintética local | `npx hyperframes tts -v <voz> -s <vel>` (lo llama `tts_chunked.sh`) |
| Parakeet | Transcripción con tiempos por palabra, para subtítulos y para los cues de las grabaciones | `npx hyperframes models install parakeet`; `npx hyperframes transcribe` |
| Playwright + Chromium headless | Grabar las interfaces reales con clics automáticos sincronizados con la voz | `scripts/record.mjs`, `login.mjs`, `probe.mjs` |
| Figma (MCP) | Storyboard, guía de estilo y réplicas de las figuras del paper; exporta PNG 1920×1080 | `use_figma` para diseñar; `get_screenshot` con `maxDimension: 1920` + `curl` para exportar |
| ffmpeg / ffprobe | Convertir, re-temporizar, recortar, comprimir y hacer GIFs | dentro del env `hfvideo` |
| Python (Pillow, numpy) | Scripts auxiliares: timecode, retime, hojas de contacto, `build.py` | `scripts/*.py`, `compose/build.py` |

## Archivos del proyecto

```
Video/
  env.sh  package.json  SCRIPT.md
  scripts/  tts_chunked.sh  login.mjs  record.mjs  probe.mjs  timecode.py  retime.py  speedup.py  make_gifs.sh
  clips/    <sesión>.mp4 + <sesión>.json (inicio de escena y "marks" para zoom)   auth.json (sesión, no se versiona)
  compose/  build.py  index.html  compositions/  hyperframes.json  meta.json
            assets/voice/Sxx.{txt,cap.txt,wav,words.json}
            assets/img/scenes/sNN.png  (escenas exportadas de Figma)
            assets/video/  (copias de clips/ que usa la composición)
  renders/  <nombre>_vN.mp4  <nombre>_vN_small.mp4
```

## Flujo

### 0. Lectura y plan
Lee el paper completo: abstract, intro, design goals, método, estudio, resultados y figuras. Propón una estructura de escenas con duración estimada (≈ 150 palabras por minuto a 1.1×) y espera mi visto bueno antes de producir.

### 1. Estilo y storyboard en Figma
En la página `<…>`:
- Crea un frame **"Video – 00 Style guide"** con paleta, tipografía (Poppins), márgenes de 120 px y la banda de subtítulos (130 px inferiores).
- Crea componentes: encabezado de escena (kicker + título) y chip.
- Haz un frame 1920×1080 por escena: `Video – NN Nombre`, en una fila.

Reglas de color:
- Un color por sistema, usado igual en todo el video.
- Navy para título, tarjetas de sección y cierre; blanco para el contenido.
- Las figuras de resultados se replican **idénticas** al paper. Mide las coordenadas en el PDF a 300 dpi.
- Nada de texto importante en la banda de subtítulos.

Revisa cada frame con `get_screenshot` antes de seguir.

### 2. Guion
- `SCRIPT.md` lleva la tabla de escenas, el texto de voz de cada una, lo que se ve, las acciones de grabación y una tabla de pronunciación.
- Por escena se crean dos archivos:
  - `compose/assets/voice/Sxx.txt`: texto para la voz, con nombres escritos como deben sonar (p. ej. "LegalXplain" → "Legal Explain").
  - `Sxx.cap.txt`: el mismo texto con la ortografía correcta, para los subtítulos.

### 3. Voz
- Corre `cd compose && bash ../scripts/tts_chunked.sh S01 … Snn`. El script hace lo siguiente:
  - genera frase por frase, porque Kokoro se come palabras en textos largos;
  - parte las frases de más de 22 palabras en `;` y `:`;
  - concatena los trozos y transcribe con Parakeet.
- Revisa la línea que imprime cada escena:
  - Si el número de palabras no cuadra o aparece una palabra rara (p. ej. "progressively" → "detainely"), reescribe la frase y regenera esa escena.
  - Los números pueden salir en dígitos ("15"); los cues deben aceptar las dos formas.
- Para elegir voz, genera la misma escena con 2–3 voces en `voice_samples/` y deja que yo elija.

### 4. Grabación de las interfaces
- **Login:** `LA_USER=… LA_PASS=… node scripts/login.mjs` guarda `clips/auth.json`. La sesión caduca, así que vuelve a hacer login justo antes de grabar. Si ves `HTTP 401` o un timeout en `prepare`, es eso.
- **Selectores:** primero explora la app con `probe.mjs` o un script de capturas y elige selectores estables (ids, `data-*`, texto).
- **Cómo graba `record.mjs`:**
  - viewport 1600×900 con zoom CSS 2×, grabado a 3200×1800;
  - cursor genérico con pulso al hacer clic;
  - oculta los widgets flotantes (feedback, chat);
  - pinta un timecode que `timecode.py` y `retime.py` usan para corregir el tiempo que pierde la grabación.
- **Acciones:** cada acción se dispara en `cue(escena, palabra)`, tomado de `Sxx.words.json`. Usa como tokens las palabras **tal como las transcribió Parakeet**, con alternativas: `['fato', 'far', …]`.
- **Ninguna acción debe bloquear a las siguientes:**
  - para hacer scroll, usa `h.smooth(sel, d)`, que anima el contenedor en la página y vuelve enseguida; nada de bucles de `mouse.wheel`;
  - no lances dos scrolls que se solapen en el mismo contenedor.
- **Zoom:** registra con `h.mark('nombre', sel[, sel2])` la caja del elemento al que se hará zoom. `build.py` la lee de `clips/<sesión>.json`; el zoom se hace en la composición, no en la grabación.
- **Revisión:** saca una hoja de contacto de cada toma con `ffmpeg … tile=4x3` y mírala antes de seguir.
- **Si cambia la voz** (velocidad o texto), **hay que volver a grabar**, porque las acciones siguen los tiempos de la voz.

### 5. Composición
- `python3 compose/build.py` genera:
  - una sub-composición por escena;
  - las escenas estáticas: el PNG de Figma con un push-in lento y "builds" sincronizados con la voz (tapas que se desvanecen o contornos que aparecen en un cue);
  - las escenas de demo: el `<video>` con `data-media-start` y una cámara (x, y, escala) que hace zoom a las marks;
  - los subtítulos en inglés:
    - grupos de ≤ 7 palabras, partidos por frases y cláusulas y equilibrados;
    - fondo navy del tamaño del texto;
    - el tiempo de cada grupo se mapea sobre los tiempos de las palabras habladas;
  - un `<audio>` por escena, **con su `data-duration`**;
  - `index.html`.
- Regla de duración, idéntica en `record.mjs` y `build.py`: cada escena dura `LEAD + voz + TAIL (+ EXTRA)`.
- La primera escena no debe hacer fade desde negro, porque el frame 0 es la miniatura del video.
- Después:
  - `npx hyperframes check --json`: cero errores; revisa los warnings.
  - `npx hyperframes snapshot --at t1,t2,…`: mira los momentos clave (cada build, cada zoom, cada resultado) y corrige posiciones.
  - Comprueba que los subtítulos no tapen nada importante de las escenas.

### 6. Render y entrega
- **Render:** `npx hyperframes render . -o ../renders/<nombre>_vN.mp4 --video-frame-format png`. El formato png es para las grabaciones de UI.
- **Versión comprimida:**
  ```
  ffmpeg -i vN.mp4 -c:v libx264 -preset slow -crf 26 -tune stillimage -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart vN_small.mp4
  ```
  - Pasa de ~84 MB a ~24 MB en 3:30.
  - Compara un recorte de texto pequeño contra el original.
  - Si hay límite de tamaño, ajusta la CRF o usa dos pasadas con bitrate objetivo.
- **Opcionales:**
  - `NOCAP=1 python3 build.py`: versión sin subtítulos;
  - `scripts/speedup.py`: acelera los silencios y corta por escena;
  - `scripts/make_gifs.sh`: GIFs.
- **Qué contarme al entregar:**
  - ruta, duración y tamaño;
  - qué revisaste y qué no (p. ej. "no lo vi entero");
  - pronunciaciones dudosas (lo que Parakeet transcribió raro);
  - partes de la demo que no pudiste confirmar.

## Reglas de trabajo
- Pregunta antes de decisiones que son mías: qué caso o documento mostrar, la voz, el orden de las escenas y si el video es anónimo.
- No borres ni sobrescribas sin mirar antes. Guarda las versiones anteriores (`_old/`, `vN`).
- Credenciales solo en variables de entorno. Nada personal en servicios externos.
- Responde en español; el video va en `<idioma>`.
