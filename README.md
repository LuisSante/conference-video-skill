# Video-Template: kit para el video de cualquier paper

Este kit produce el video de presentación de un paper con el mismo flujo y la misma calidad que `legalxai_v2.mp4` (EuroVis 2027): storyboard y figuras en Figma, voz Kokoro, grabaciones reales con zoom, composición en HyperFrames con subtítulos, render y compresión.

## Instalación (desde GitHub)

Requisitos: Linux o macOS, `git`, `curl` y [Claude Code](https://claude.com/claude-code). En Claude hay que tener activo el conector de **Figma**.

```bash
git clone https://github.com/<usuario>/conference-video-skill.git ~/conference-video-skill
bash ~/conference-video-skill/setup.sh
```

- **Qué hace `setup.sh`:** instala todo y enlaza la skill en `~/.claude/skills/paper-video`.
- **No muevas la carpeta clonada después:** la skill es un enlace hacia ella. Si la mueves, vuelve a correr `setup.sh`.
- **Actualizar:** `cd ~/conference-video-skill && git pull`. Las mejoras de la skill y de los motores se aplican a los videos nuevos.
- **Comprobar:** abre Claude Code y escribe `/paper-video`. Si aparece, quedó instalada.

## Subcomandos

En Claude Code: `/paper-video <subcomando>`. En la terminal: `pv <subcomando>`.

| Subcomando | Qué hace |
|---|---|
| `install` | Instala o repara las herramientas (`setup.sh`) |
| `doctor [Videos]` | Revisa herramientas y, si le das la carpeta, también el material, los sistemas (si responden y cómo arrancarlos) y los logins. Marca ✅ ⚠️ ❌ |
| `new <paper>` | Crea `<paper>/Videos/`, lee el paper (LaTeX, PDF o Word), convierte las figuras a PNG de 300 dpi, deja un resumen en `inputs/paper/summary.md` y rellena `inputs/video.yaml` |
| `scan [Videos]` | Vuelve a leer el paper después de añadir material |
| `status [Videos]` | En qué paso va el video (1–7), qué quedó desactualizado y qué sigue |
| `render [Videos]` | Compila, revisa, renderiza `renders/<nombre>_vN.mp4` y hace la copia comprimida |

`inputs/video.yaml` es el único sitio con la configuración del video: conferencia, anonimato, voz, límites, paper, Figma y sistemas de las demos. Las credenciales nunca van ahí: solo el nombre de sus variables.

## Uso

1. **Una vez por máquina:** `bash setup.sh`. Instala conda (si falta), el env `hfvideo`, Kokoro, Parakeet, Playwright + Chromium y las skills de HyperFrames, y registra la skill `paper-video` en Claude Code. Se puede volver a correr sin problema.
2. **En Claude Code**, dentro del paper: *"haz el video del paper en `<carpeta del paper>`"*. Claude carga la skill `paper-video` y:
   - crea `<paper>/Videos/` con `new_video.sh`;
   - lee el paper y te pide en un solo mensaje lo que falte: conferencia, si es anónimo, duración, voz, sistemas a mostrar con su URL y su caso, credenciales, archivo de Figma y material;
   - te propone el guion y espera tu visto bueno;
   - hace el storyboard en Figma, la voz, las grabaciones, la composición, el render y la versión comprimida;
   - al final te dice qué revisó y qué no.

Sin Claude, también se puede crear la carpeta a mano con `bash new_video.sh <carpeta del paper>`.

Además hace falta el conector de **Figma** activo en Claude.

## Contenido

| Ruta | Qué es |
|---|---|
| `setup.sh` | Instalador de las herramientas |
| `pv`, `pv.py` | Comando con los subcomandos (`setup.sh` lo enlaza en `~/.local/bin/pv`) |
| `template/inputs/video.yaml` | Configuración del video, una por paper |
| `new_video.sh` | Crea `<paper>/Videos/` desde `template/`. `node_modules` es un enlace a las herramientas compartidas (`~/.cache/paper-video/tools`), así que no copia nada pesado al paper |
| `skill/SKILL.md` | El flujo completo que sigue Claude. Está enlazado en `~/.claude/skills/paper-video`, así que lo que edites aquí se aplica directamente |
| `template/` | Lo que se copia a cada paper |
| `template/scripts/record.mjs`, `template/compose/build.py` | Motores genéricos: grabación y composición. **No se editan por paper** |
| `template/sessions.mjs` | **Por paper:** qué se graba de cada sistema, con login, clics sincronizados con palabras de la voz y marcas para el zoom |
| `template/compose/scenes.py` | **Por paper:** orden de escenas, apariciones sincronizadas con la voz y zooms de cámara |
| `template/timing.json` | LEAD, TAIL y pausas extra por escena, compartidos por grabación y composición |
| `template/SCRIPT.md` | Plantilla del guion: escenas, texto de voz, estilo y tabla de pronunciación |
| `template/scripts/*` | Ayudas: `tts_chunked.sh`, `voice_samples.sh`, `login.mjs`, `probe/labels/textprobe/shot.mjs`, `contact_sheet.sh`, `draw_builds.py`, `tile.py`, `compress.sh`, `speedup.py`, `make_gifs.sh`, `timecode.py`, `retime.py` |
| `examples/legalxai/` | El video de referencia: `SCRIPT.md`, `sessions.mjs`, `scenes.py` y `timing.json` usados para `legalxai_v2.mp4` |

## Estructura de `<paper>/Videos/`

```
Videos/
  env.sh  timing.json  sessions.mjs  SCRIPT.md  .gitignore
  scripts/                          motores y ayudas
  clips/                            tomas grabadas (+ auth.json, ignorado)
  compose/  build.py  scenes.py  index.html  compositions/
            assets/voice/Sxx.{txt,cap.txt,wav,words.json}
            assets/img/scenes/sNN.png      (frames de Figma 1920×1080)
            assets/img/figures/            (material extra)
            assets/video/                  (copias de las tomas)
  renders/  <nombre>_vN.mp4  <nombre>_vN_small.mp4
```

El `.gitignore` deja fuera de Overleaf y git lo pesado y lo privado: `node_modules`, tomas, renders y la sesión `auth.json`.

## Comandos (dentro de `Videos/`, después de `source env.sh`)

```bash
bash scripts/voice_samples.sh S02                         # muestras de voces para elegir
(cd compose && bash ../scripts/tts_chunked.sh S01 S02 …)  # voz + tiempos por palabra
APP1_USER=… APP1_PASS=… node scripts/login.mjs            # login (credenciales solo en el entorno)
node scripts/record.mjs <sesión>                          # grabación sincronizada con la voz
bash scripts/contact_sheet.sh clips/<sesión>.mp4 hoja.png 5 3
python3 scripts/draw_builds.py                            # comprobar las cajas de las apariciones
(cd compose && python3 build.py && npx hyperframes check --json)
(cd compose && npx hyperframes snapshot --at 10,20,30)
(cd compose && npx hyperframes render . -o ../renders/video_v1.mp4 --video-frame-format png)
bash scripts/compress.sh renders/video_v1.mp4             # o MAXMB=50 para un límite de tamaño
```

## Licencia

MIT (ver `LICENSE`). Cubre el código y los textos de este repositorio. Las herramientas que instala `setup.sh` (HyperFrames, Kokoro, Parakeet, Playwright, ffmpeg…) tienen sus propias licencias.

## Para mejorar el kit

- Un cambio en `template/scripts/record.mjs` o `template/compose/build.py` vale para los papers nuevos. Los existentes conservan su copia; si quieres actualizarlos, copia el archivo a su `Videos/`.
- Un cambio en `skill/SKILL.md` cambia el flujo que sigue Claude.
- `PROMPT_VIDEO_PAPER.md` es el prompt anterior; la skill lo reemplaza.
