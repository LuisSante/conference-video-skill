#!/usr/bin/env python3
"""pv — command line of the conference-video kit (the paper-video skill calls it; you can too).

  pv install                 install or repair the tools (runs setup.sh)
  pv doctor [Videos]         check the tools; with a Videos folder also the material, the systems and the logins
  pv new <paper folder>      create <paper>/Videos, scan the paper, prefill inputs/video.yaml, report what is missing
  pv scan [Videos]           scan the paper again (after adding material): text, sections, figures -> PNG
  pv status [Videos]         stage of the video, stale parts (e.g. recordings older than the voice) and next step
  pv render [Videos]         build + check + render renders/<name>_vN.mp4 + compressed copy

[Videos] defaults to the current folder. Output marks: ✅ ready · ⚠️ check · ❌ missing.
"""
import json, os, re, shutil, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path

KIT = Path(__file__).resolve().parent
TOOLS = Path(os.environ.get('PAPER_VIDEO_TOOLS', Path.home() / '.cache/paper-video/tools'))
HOME = Path.home()


# ------------------------------------------------------------------ environment
def conda_root():
    try:
        return Path(subprocess.run(['conda', 'info', '--base'], capture_output=True, text=True, check=True).stdout.strip())
    except Exception:
        for p in (HOME / 'miniconda3', HOME / 'anaconda3', HOME / 'miniforge3'):
            if (p / 'bin/conda').exists():
                return p
    return HOME / 'miniconda3'


ENV = conda_root() / 'envs/hfvideo'
EPY = ENV / 'bin/python'

try:
    import yaml
except ImportError:                     # re-run with the kit's Python, which has PyYAML
    if EPY.exists() and Path(sys.executable).resolve() != EPY.resolve() and not os.environ.get('PV_REEXEC'):
        os.environ['PV_REEXEC'] = '1'
        os.execv(str(EPY), [str(EPY), __file__, *sys.argv[1:]])
    yaml = None


def env_vars():
    e = dict(os.environ)
    e['PATH'] = f"{ENV / 'bin'}:{e.get('PATH', '')}"
    e.update(HYPERFRAMES_NO_TELEMETRY='1', DO_NOT_TRACK='1', HYPERFRAMES_PYTHON=str(EPY))
    return e


def run(cmd, cwd=None, check=False, quiet=True):
    r = subprocess.run(cmd, cwd=cwd, env=env_vars(), capture_output=quiet, text=True, shell=isinstance(cmd, str))
    if check and r.returncode:
        sys.exit(f'failed: {cmd}\n{(r.stderr or "")[-2000:]}')
    return r


def which(x):
    return shutil.which(x, path=f"{ENV / 'bin'}:{os.environ.get('PATH', '')}")


class Report:
    def __init__(self, title):
        self.title, self.rows = title, []

    def add(self, mark, what, detail=''):
        self.rows.append((mark, what, detail))

    ok = lambda s, w, d='': s.add('✅', w, d)
    warn = lambda s, w, d='': s.add('⚠️', w, d)
    bad = lambda s, w, d='': s.add('❌', w, d)

    def show(self):
        print(f'\n## {self.title}')
        for m, w, d in self.rows:
            print(f'{m} {w}' + (f' — {d}' if d else ''))
        return sum(1 for m, *_ in self.rows if m == '❌')


# ------------------------------------------------------------------ doctor: tools
def doctor_tools():
    r = Report('Tools')
    if not ENV.exists():
        r.bad('conda env hfvideo', f'{ENV} missing → pv install')
        r.show(); return 1
    r.ok('conda env hfvideo', str(ENV))
    nv = run([str(ENV / 'bin/node'), '--version']).stdout.strip().lstrip('v')
    a, b = (list(map(int, nv.split('.')[:2])) + [0, 0])[:2] if nv else (0, 0)
    (r.ok if (a, b) >= (22, 19) else r.bad)('Node ≥ 22.19', nv or 'not found')
    for x in ('ffmpeg', 'ffprobe'):
        (r.ok if which(x) else r.bad)(x, which(x) or 'not found → pv install')
    mods = run([str(EPY), '-c', 'import kokoro_onnx, soundfile, PIL, numpy, yaml; print("ok")']).stdout.strip()
    (r.ok if mods == 'ok' else r.bad)('Python packages (kokoro-onnx, soundfile, Pillow, numpy, PyYAML)', '' if mods == 'ok' else '→ pv install')
    hf = TOOLS / 'node_modules/hyperframes/package.json'
    (r.ok if hf.exists() else r.bad)('HyperFrames', json.load(open(hf))['version'] if hf.exists() else f'{TOOLS} → pv install')
    (r.ok if (TOOLS / 'node_modules/playwright').exists() else r.bad)('Playwright')
    chrome = list((HOME / '.cache/ms-playwright').glob('chromium*'))
    (r.ok if chrome else r.bad)('Chromium for Playwright', '' if chrome else '→ pv install')
    pk = HOME / '.cache/hyperframes/parakeet'
    (r.ok if pk.exists() and any(pk.iterdir()) else r.bad)('Parakeet (word timings)', '' if pk.exists() else '→ pv install')
    tts = HOME / '.cache/hyperframes/tts'
    (r.ok if tts.exists() else r.warn)('Kokoro voice model', '' if tts.exists() else 'downloads on first use')
    link = HOME / '.claude/skills/paper-video'
    (r.ok if link.exists() and link.resolve() == (KIT / 'skill').resolve() else r.bad)('paper-video skill', str(link) + ('' if link.exists() else ' → pv install'))
    (r.ok if (HOME / '.claude/skills/hyperframes').exists() else r.warn)('HyperFrames skills', '' if (HOME / '.claude/skills/hyperframes').exists() else '→ pv install')
    for x, why in (('pdftotext', 'paper text from PDF'), ('pdftoppm', 'figures at 300 dpi'), ('pandoc', 'Word papers')):
        (r.ok if which(x) else r.warn)(x, why if which(x) else f'needed for {why} → pv install')
    free = shutil.disk_usage(HOME).free / 1e9
    (r.ok if free > 5 else r.warn)('Free disk', f'{free:.0f} GB')
    r.add('ℹ️', 'Figma connector', 'checked by Claude (whoami); optional: without it scenes are built in HTML')
    return r.show()


# ------------------------------------------------------------------ paper scanning
def find_paper(root: Path):
    """main LaTeX file, PDF and Word files under root (Videos/ and build dirs excluded)"""
    skip = {'Videos', 'Video', 'node_modules', '.git', 'renders', 'clips'}
    files = [p for p in root.rglob('*') if p.is_file() and not (set(p.relative_to(root).parts) & skip) and len(p.relative_to(root).parts) <= 4]
    tex = []
    for p in files:
        if p.suffix == '.tex':
            try:
                s = p.read_text(errors='ignore')
            except Exception:
                continue
            if '\\documentclass' in s and '\\begin{document}' in s:
                tex.append(p)
    tex.sort(key=lambda p: (p.stem != 'main', 'supp' in p.stem.lower(), len(str(p))))
    pdfs = sorted((p for p in files if p.suffix.lower() == '.pdf'), key=lambda p: (p.stem != (tex[0].stem if tex else 'main'), len(str(p))))
    docx = [p for p in files if p.suffix.lower() == '.docx' and not p.name.startswith('~$')]
    return tex, pdfs, docx


def braced(s, i):
    """content of the {...} group starting at s[i] == '{'"""
    depth, j = 0, i
    while j < len(s):
        if s[j] == '{': depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0: return s[i + 1:j], j + 1
        j += 1
    return s[i + 1:], len(s)


def latex_flat(main: Path, seen=None):
    """main .tex with \\input / \\include expanded (comments removed)"""
    seen = seen or set()
    if main in seen or not main.exists(): return ''
    seen.add(main)
    s = re.sub(r'(?<!\\)%.*', '', main.read_text(errors='ignore'))
    def sub(m):
        name = m.group(2)
        p = (main.parent / name)
        p = p if p.suffix == '.tex' else p.with_suffix('.tex')
        if not p.exists(): p = (main.parent.parent / name).with_suffix('.tex')
        return latex_flat(p, seen)
    return re.sub(r'\\(input|include)\{([^}]+)\}', sub, s)


def clean_tex(s):
    s = re.sub(r'\\(textbf|textit|emph|texttt|textsc|mbox|text)\{([^{}]*)\}', r'\2', s)
    s = re.sub(r'\\(cite|ref|label|autoref|cref|Cref|eqref)\*?(\[[^]]*\])?\{[^}]*\}', '', s)
    s = re.sub(r'~', ' ', s)
    s = re.sub(r'\\[a-zA-Z]+\*?(\[[^]]*\])?', '', s)
    return re.sub(r'\s+', ' ', s.replace('{', '').replace('}', '')).strip()


def scan_latex(main: Path):
    s = latex_flat(main)
    out = {'format': 'latex', 'source': str(main)}
    m = re.search(r'\\title(\[[^]]*\])?\{', s)
    if m: out['title'] = clean_tex(braced(s, m.end() - 1)[0])
    m = re.search(r'\\begin\{abstract\}(.*?)\\end\{abstract\}', s, re.S)
    if m: out['abstract'] = clean_tex(m.group(1))[:3000]
    out['sections'] = [(lvl, clean_tex(t)) for lvl, t in re.findall(r'\\(section|subsection)\*?\{([^}]*)\}', s)]
    gp = re.findall(r'\\graphicspath\{\s*((?:\{[^}]*\}\s*)+)\}', s)
    paths = [main.parent] + [main.parent / g for grp in gp for g in re.findall(r'\{([^}]*)\}', grp)]
    figs = []
    for env in re.finditer(r'\\begin\{(figure\*?|teaserfigure)\}(.*?)\\end\{\1\}', s, re.S):
        body = env.group(2)
        cap = ''
        mc = re.search(r'\\caption(\[[^]]*\])?\{', body)
        if mc: cap = clean_tex(braced(body, mc.end() - 1)[0])
        lab = (re.search(r'\\label\{([^}]*)\}', body) or [None, ''])[1]
        for g in re.findall(r'\\includegraphics\s*(?:\[[^]]*\])?\{([^}]*)\}', body):
            f = None
            for base in paths:
                for ext in ('', '.pdf', '.png', '.jpg', '.jpeg', '.eps'):
                    c = base / (g + ext)
                    if c.is_file(): f = c; break
                if f: break
            if any(x['file'] == (str(f) if f else g) for x in figs):
                continue                                   # same figure included twice (e.g. paper + appendix)
            figs.append({'file': str(f) if f else g, 'exists': bool(f), 'label': lab, 'caption': cap[:400]})
    # figures outside figure environments (teasers in \teaser{} or in a \newcommand, minipages…): any other
    # \includegraphics, with the nearest following caption/label
    for m in re.finditer(r'\\includegraphics\s*(?:\[[^]]*\])?\{([^}]*)\}', s):
        g = m.group(1)
        if '#' in g or any(x['file'].endswith(g) or Path(x['file']).stem == Path(g).stem for x in figs):
            continue
        f = next((b / (g + e) for b in paths for e in ('', '.pdf', '.png', '.jpg', '.jpeg', '.eps') if (b / (g + e)).is_file()), None)
        near = s[m.end():m.end() + 1500]
        mc = re.search(r'\\caption(\[[^]]*\])?\{', near)
        cap = clean_tex(braced(near, mc.end() - 1)[0]) if mc else ''
        lab = (re.search(r'\\label\{([^}]*)\}', near) or [None, ''])[1]
        entry = {'file': str(f) if f else g, 'exists': bool(f), 'label': lab, 'caption': cap[:400]}
        figs.insert(0, entry) if 'teaser' in (g + lab).lower() else figs.append(entry)
    out['figures'] = figs
    out['tables'] = len(re.findall(r'\\begin\{table\*?\}', s))
    out['text'] = clean_tex(s[s.find('\\begin{document}'):])
    return out


def pdf_title(pdf: Path):
    """title from the PDF metadata, else the first plausible line of page 1 (skipping running headers)"""
    if which('pdfinfo'):
        m = re.search(r'^Title:\s*(.+)$', run(['pdfinfo', str(pdf)]).stdout, re.M)
        if m and len(m.group(1).split()) >= 3 and not re.search(r'\.(tex|dvi|docx?)$|^untitled|^microsoft', m.group(1), re.I):
            return m.group(1).strip()
    t = run(['pdftotext', '-f', '1', '-l', '1', str(pdf), '-']).stdout if which('pdftotext') else ''
    for l in t.splitlines():
        l = l.strip()
        if len(l.split()) >= 3 and not re.search(r'volume|conference|proceedings|journal|©|doi|arxiv|preprint|submitted|\d{4}\)|^\d', l, re.I):
            return l
    return ''


def scan_pdf(pdf: Path, work: Path):
    """PDF only: the text, and the list of figures found by their captions. The figure files are asked from the
    user (inputs/figures/): crops of a PDF lose quality and often cut subfigures"""
    out = {'format': 'pdf', 'source': str(pdf), 'title': pdf_title(pdf), 'figures': [],
           'note': 'PDF source: only the text is read. Put one file per figure (PDF, PNG or JPG, named with its '
                   'number: fig3.pdf, figure_3.png) in inputs/figures/ and run pv scan.'}
    if which('pdftotext'):
        run(['pdftotext', str(pdf), str(work / 'paper.txt')])               # reading order, column by column
        if (work / 'paper.txt').exists(): out['text'] = (work / 'paper.txt').read_text(errors='ignore')
    seen = {}
    for m in re.finditer(r'(?m)^\s*(?:Figure|Fig\.)\s*(\d+)\s*[:.|]\s*(.+)$', out.get('text', '')):
        seen.setdefault(int(m.group(1)), m.group(2).strip())
    out['figures'] = [{'file': f'Figure {n}', 'exists': False, 'num': n, 'label': f'fig{n}', 'caption': cap}
                      for n, cap in sorted(seen.items())]
    return out


def add_user_figures(videos: Path, info: dict):
    """figure files the user put in inputs/figures/: matched to the paper's figures by the number in the file name"""
    d = videos / 'inputs/figures'
    files = sorted(p for p in d.glob('*') if p.suffix.lower() in ('.pdf', '.png', '.jpg', '.jpeg')) if d.is_dir() else []
    figs = info.setdefault('figures', [])
    for p in files:
        m = re.search(r'(\d+)', p.stem); n = int(m.group(1)) if m else None
        f = next((f for f in figs if n is not None and f.get('num') == n), None)
        if f: f.update(file=str(p), exists=True)
        else: figs.append({'file': str(p), 'exists': True, 'num': n, 'label': p.stem, 'caption': '(file from inputs/figures/)'})


def scan_docx(doc: Path, work: Path):
    """Word or HTML (e.g. a challenge answer sheet saved from Word) through pandoc; images are copied to media/"""
    html = doc.suffix.lower() in ('.htm', '.html')
    out = {'format': 'html' if html else 'docx', 'source': str(doc)}
    if which('pandoc'):
        md = work / 'paper.md.txt'
        shutil.rmtree(work / 'media', ignore_errors=True)
        run(['pandoc', str(doc), '-f', 'html' if html else 'docx', '-t', 'gfm-raw_html', '-o', str(md),
             f'--resource-path={doc.parent}', f'--extract-media={work / "media"}'])
        if md.exists():
            t = md.read_text(errors='ignore'); out['text'] = t
            out['title'] = next((l.lstrip('# ').strip() for l in t.splitlines() if l.strip()), '')
            out['sections'] = [('section', l.lstrip('# ').strip()) for l in t.splitlines() if re.match(r'#{1,2} ', l)]
        out['figures'] = [{'file': str(p), 'exists': True, 'label': '', 'caption': ''} for p in sorted((work / 'media').rglob('*')) if p.is_file()]
    return out


def to_png(src: Path, dst: Path):
    """figure file -> PNG (PDF/EPS at 300 dpi)"""
    if src.suffix.lower() in ('.png', '.jpg', '.jpeg'):
        shutil.copy(src, dst.with_suffix(src.suffix.lower())); return dst.with_suffix(src.suffix.lower())
    if src.suffix.lower() == '.pdf' and which('pdftoppm'):
        run(['pdftoppm', '-r', '300', '-png', '-singlefile', str(src), str(dst.with_suffix(''))])
        return dst.with_suffix('.png') if dst.with_suffix('.png').exists() else None
    return None


def scan(videos: Path, quiet=False):
    """read the paper (LaTeX, PDF, Word or HTML): inputs/paper/{summary.md, text.txt, figures.json}, figures as PNG in
    compose/assets/img/figures/, and the paper fields of inputs/video.yaml when they are still placeholders"""
    cfg = load_cfg(videos)
    work = videos / 'inputs/paper'; work.mkdir(parents=True, exist_ok=True)
    src = (cfg.get('paper') or {}).get('source', '')
    src = (videos / src).resolve() if src and '<' not in str(src) else None
    tex, pdfs, docx = find_paper(videos.parent)
    if not src:
        src = tex[0] if tex else (docx[0] if docx else (pdfs[0] if pdfs else None))
    if not src or not src.exists():
        print('❌ no paper found next to Videos/ (main .tex, .pdf or .docx): put it in the paper folder or set paper.source (also .htm/.html)')
        return None
    if src.suffix == '.tex':
        info = scan_latex(src)
        pdf = src.with_suffix('.pdf')
        if pdf.exists(): info['pdf'] = str(pdf)
    elif src.suffix.lower() == '.pdf':
        info = scan_pdf(src, work); info['pdf'] = str(src)
    else:
        info = scan_docx(src, work)
    add_user_figures(videos, info)
    figdir = videos / 'compose/assets/img/figures'; figdir.mkdir(parents=True, exist_ok=True)
    for old in figdir.glob('fig[0-9][0-9]_*'):          # regenerated on every scan (files you add with other names stay)
        old.unlink()
    for i, f in enumerate(info.get('figures', []), 1):
        if f['exists']:
            name = re.sub(r'[^A-Za-z0-9_-]+', '_', Path(f['file']).stem)[:40]
            p = to_png(Path(f['file']), figdir / f'fig{i:02d}_{name}.png')
            f['png'] = os.path.relpath(p, videos) if p else None
    (work / 'text.txt').write_text(info.get('text', ''))
    json.dump({k: v for k, v in info.items() if k != 'text'}, open(work / 'figures.json', 'w'), indent=1, ensure_ascii=False)
    lines = [f"# Paper summary (pv scan, {time.strftime('%Y-%m-%d %H:%M')})", '',
             f"- **Source:** `{os.path.relpath(src, videos)}` ({info['format']})",
             f"- **PDF:** `{os.path.relpath(info['pdf'], videos)}`" if info.get('pdf') else '- **PDF:** not found',
             f"- **Title:** {info.get('title', '?')}", f"- **Tables:** {info.get('tables', '?')}", '']
    if info.get('note'): lines += [f"> {info['note']}", '']
    if info.get('pages'): lines += [f"- **Pages rendered:** `inputs/paper/pages/` ({info['pages']})", '']
    if info.get('abstract'): lines += ['## Abstract', '', info['abstract'], '']
    if info.get('sections'): lines += ['## Sections', ''] + [('- ' if l == 'section' else '  - ') + t for l, t in info['sections']] + ['']
    lines += ['## Figures', '', '| # | File | PNG | Caption |', '|---|---|---|---|']
    for i, f in enumerate(info.get('figures', []), 1):
        lines.append(f"| {i} | `{os.path.relpath(f['file'], videos) if f['exists'] else f['file'] + ' (MISSING)'}` | "
                     f"{'`' + f['png'] + '`' if f.get('png') else '—'} | {f['caption'][:160].replace('|', '/')} |")
    (work / 'summary.md').write_text('\n'.join(lines) + '\n')
    # prefill the paper fields of video.yaml
    raw = (videos / 'inputs/video.yaml').read_text()
    rel = lambda p: os.path.relpath(p, videos)
    if '<path to main.tex' in raw: raw = re.sub(r'source: "<path to main\.tex[^"]*"', f'source: "{rel(src)}"', raw)
    if '<compiled PDF' in raw and info.get('pdf'): raw = re.sub(r'pdf: "<compiled PDF[^"]*"', f'pdf: "{rel(info["pdf"])}"', raw)
    if '<exact title>' in raw and info.get('title'): raw = raw.replace('"<exact title>"', json.dumps(info['title'], ensure_ascii=False))
    if info.get('figures'):                              # the figures block is regenerated on every scan
        figs = [f['png'] for f in info['figures'] if f.get('png')]
        block = 'figures:\n' + ''.join(f'  - "{p}"\n' for p in figs)
        raw = re.sub(r'^figures:.*?(?=^\S|\Z)', lambda m: block + '\n', raw, flags=re.M | re.S)
    (videos / 'inputs/video.yaml').write_text(raw)
    if not quiet:
        n = len(info.get('figures', [])); ok = sum(1 for f in info.get('figures', []) if f.get('png'))
        print(f"✅ paper: {rel(src)} ({info['format']}) — {info.get('title', '?')}")
        print(f"{'✅' if ok == n else '⚠️'} figures: {ok}/{n} converted to PNG in compose/assets/img/figures/")
        print(f'   summary: {rel(work / "summary.md")}')
    return info


# ------------------------------------------------------------------ video.yaml and material
def load_cfg(videos: Path):
    p = videos / 'inputs/video.yaml'
    if not p.exists(): return {}
    if yaml is None:
        sys.exit('PyYAML missing → pv install')
    try:
        return yaml.safe_load(p.read_text()) or {}
    except Exception as e:
        sys.exit(f'inputs/video.yaml does not parse: {e}')


def placeholder(v):
    return v is None or (isinstance(v, str) and ('<' in v and '>' in v))


def doctor_project(videos: Path):
    r = Report(f'Material — {videos}')
    if not (videos / 'inputs/video.yaml').exists():
        r.bad('inputs/video.yaml', 'not a Videos folder made by pv new'); return r.show()
    c = load_cfg(videos)
    for k, why in (('venue', 'kicker of the title'), ('anonymous', 'authors or not'), ('output_name', 'file names'), ('max_length', 'target length')):
        (r.bad if placeholder(c.get(k)) else r.ok)(k, str(c.get(k)) if not placeholder(c.get(k)) else f'missing ({why})')
    if c.get('anonymous') is False and not c.get('authors'):
        r.warn('authors', 'not anonymous but no authors given')
    p = c.get('paper') or {}
    for k in ('source', 'pdf', 'title'):
        v = p.get(k)
        if placeholder(v) and k == 'pdf': r.warn('paper.pdf', 'optional: the compiled PDF of a LaTeX paper')
        elif placeholder(v): r.bad(f'paper.{k}', 'missing → pv scan, or fill it')
        elif k != 'title' and not (videos / v).exists(): r.bad(f'paper.{k}', f'{v} not found')
        else: r.ok(f'paper.{k}', str(v))
    s = videos / 'inputs/paper/summary.md'
    (r.ok if s.exists() else r.warn)('paper scanned', str(s.relative_to(videos)) if s.exists() else 'run pv scan')
    figs = c.get('figures') or []
    miss = [f for f in figs if not (videos / f).exists()]
    (r.ok if figs and not miss else r.warn)('figures', f'{len(figs) - len(miss)}/{len(figs)} present' + (f'; missing {miss[:3]}' if miss else ''))
    fj = videos / 'inputs/paper/figures.json'
    asked = [f for f in (json.load(open(fj)).get('figures', []) if fj.exists() else []) if not f.get('exists')]
    if asked:
        r.bad('figure files', f"{len(asked)} missing: {', '.join(f['file'] for f in asked[:8])} → put them in inputs/figures/ (fig3.pdf …), then pv scan")
    fg = (c.get('figma') or {}).get('file')
    (r.ok if fg and not placeholder(fg) else r.warn)('Figma file', fg if fg and not placeholder(fg) else 'none: scenes will be built in HTML, or give a file URL')
    systems = c.get('systems') or []
    if not systems: r.warn('systems', 'none listed: video without demos (confirm)')
    auth = videos / 'clips/auth.json'
    for sy in systems:
        key, url = sy.get('key', '?'), sy.get('url', '')
        try:
            code = urllib.request.urlopen(url, timeout=3).status
            r.ok(f"system {sy.get('name', key)}", f'{url} answers ({code})')
        except urllib.error.HTTPError as e:
            (r.ok if e.code < 500 else r.bad)(f"system {sy.get('name', key)}", f'{url} → HTTP {e.code}')
        except Exception:
            r.bad(f"system {sy.get('name', key)}", f'{url} does not answer' + (f" → start it: {sy['start']}" if sy.get('start') else ''))
        if sy.get('login_env'):
            e = sy['login_env'].upper()
            have = all(os.environ.get(f'{e}_{x}') for x in ('USER', 'PASS'))
            r.add('ℹ️', f'login {key}', f'credentials go in {e}_USER / {e}_PASS when running login.mjs' + (' (set now)' if have else ''))
    if systems:
        if auth.exists():
            age = (time.time() - auth.stat().st_mtime) / 3600
            (r.ok if age < 2 else r.warn)('saved logins', f'clips/auth.json is {age:.1f} h old' + (' → log in again before recording' if age >= 2 else ''))
        else:
            r.warn('saved logins', 'none yet → node scripts/login.mjs before recording')
        sm = (videos / 'sessions.mjs').read_text() if (videos / 'sessions.mjs').exists() else ''
        for sy in systems:
            k = sy.get('key', '')
            (r.ok if re.search(rf'^\s*{re.escape(k)}\s*:', sm, re.M) else r.warn)(f'session {k} in sessions.mjs', '' if k in sm else 'not written yet')
    return r.show()


# ------------------------------------------------------------------ status
def newest(paths):
    ts = [p.stat().st_mtime for p in paths if p.exists()]
    return max(ts) if ts else 0


def status(videos: Path):
    r = Report(f'Status — {videos}')
    nxt = []
    c = load_cfg(videos)
    miss = [k for k in ('venue', 'anonymous', 'output_name') if placeholder(c.get(k))] + \
           [f'paper.{k}' for k in ('source', 'title') if placeholder((c.get('paper') or {}).get(k))]
    (r.bad if miss else r.ok)('1 inputs (video.yaml)', 'missing ' + ', '.join(miss) if miss else 'complete')
    if miss: nxt.append('fill inputs/video.yaml (pv scan fills the paper part)')
    script = (videos / 'SCRIPT.md').read_text() if (videos / 'SCRIPT.md').exists() else ''
    sc_ok = '### S01' in script and '<spoken text>' not in script
    (r.ok if sc_ok else r.bad)('2 script (SCRIPT.md)', 'written' if sc_ok else 'still the template')
    if not sc_ok: nxt.append('write SCRIPT.md and get it approved')
    sys.path.insert(0, str(videos / 'compose'))
    scenes = []
    try:
        cwd = os.getcwd(); os.chdir(videos / 'compose')
        import importlib
        for m in ('scenes', 'build'):
            sys.modules.pop(m, None)
        scenes = importlib.import_module('scenes').SCENES
    except Exception as e:
        r.warn('compose/scenes.py', f'does not load: {str(e)[:120]}')
    finally:
        os.chdir(cwd)
    img = [s for s in scenes if s[1] == 'img']; rec = [s for s in scenes if s[1] == 'rec']
    pngs = [videos / f'compose/assets/img/scenes/{s[2]}.png' for s in img]
    missing_png = [p.name for p in pngs if not p.exists()]
    if not scenes: r.bad('3 storyboard (HTML/Figma → scenes PNG)', 'SCENES empty in compose/scenes.py'); nxt.append('build the scenes (HTML in compose/scenes_html/, or Figma), export PNGs, list them in scenes.py')
    else: (r.bad if missing_png else r.ok)('3 storyboard', f'{len(img) - len(missing_png)}/{len(img)} scene PNGs' + (f'; missing {missing_png[:4]}' if missing_png else ''))
    voice = videos / 'compose/assets/voice'
    sids = sorted(p.stem for p in voice.glob('S*.txt') if not p.stem.endswith('.cap'))
    stale_v = [s for s in sids if not (voice / f'{s}.words.json').exists() or (voice / f'{s}.wav').stat().st_mtime < (voice / f'{s}.txt').stat().st_mtime] if sids else []
    if not sids: r.bad('4 voice', 'no Sxx.txt yet'); nxt.append('write compose/assets/voice/Sxx.txt + .cap.txt, then tts_chunked.sh')
    else: (r.bad if stale_v else r.ok)('4 voice', f'{len(sids) - len(stale_v)}/{len(sids)} scenes generated' + (f'; regenerate {stale_v}' if stale_v else ''))
    if stale_v: nxt.append(f'(cd compose && bash ../scripts/tts_chunked.sh {" ".join(stale_v)})')
    for s in rec:
        sid, name = s[0], s[2]
        clip = videos / f'clips/{name}.mp4'
        if not clip.exists():
            r.bad(f'5 recording {name}', 'not recorded'); nxt.append(f'node scripts/login.mjs && node scripts/record.mjs {name}')
        elif clip.stat().st_mtime < newest([voice / f'{sid}.wav']):
            r.bad(f'5 recording {name}', f'older than the voice of {sid} → record again'); nxt.append(f'node scripts/record.mjs {name}  (voice changed)')
        else:
            r.ok(f'5 recording {name}', str(clip.relative_to(videos)))
    idx = videos / 'compose/index.html'
    inputs_t = newest([*voice.glob('*'), *pngs, *(videos / f'clips/{s[2]}.mp4' for s in rec), videos / 'compose/scenes.py', videos / 'timing.json'])
    if not idx.exists(): r.bad('6 composition', 'not built')
    elif idx.stat().st_mtime < inputs_t: r.warn('6 composition', 'older than its inputs → python3 build.py')
    else: r.ok('6 composition', 'up to date')
    if not idx.exists() or idx.stat().st_mtime < inputs_t: nxt.append('(cd compose && python3 build.py && npx hyperframes check --json), then snapshots')
    rs = sorted((videos / 'renders').glob('*_v*.mp4'), key=lambda p: p.stat().st_mtime)
    full = [p for p in rs if not p.stem.endswith('_small')]
    if not full: r.bad('7 render', 'none yet')
    elif idx.exists() and full[-1].stat().st_mtime < idx.stat().st_mtime: r.warn('7 render', f'{full[-1].name} is older than the composition')
    else: r.ok('7 render', f'{full[-1].name}' + (' + compressed' if any(p.stem == full[-1].stem + '_small' for p in rs) else ' (no compressed copy yet)'))
    if not full or (idx.exists() and full[-1].stat().st_mtime < idx.stat().st_mtime): nxt.append('pv render')
    r.show()
    print('\nNext: ' + (nxt[0] if nxt else 'done — review the video and report'))
    for n in nxt[1:4]:
        print('      ' + n)


# ------------------------------------------------------------------ render
def render(videos: Path):
    c = load_cfg(videos)
    name = c.get('output_name') if not placeholder(c.get('output_name')) else videos.parent.name.lower()
    name = re.sub(r'[^a-z0-9_-]+', '-', str(name).lower()).strip('-')
    comp = videos / 'compose'
    print('build…'); run([str(EPY), 'build.py'], cwd=comp, check=True)
    print('check…')
    chk = run(['npx', 'hyperframes', 'check', '--json'], cwd=comp)
    try:
        d = json.loads(chk.stdout)
        def walk(o):
            if isinstance(o, dict):
                if 'severity' in o and 'code' in o: yield o
                for v in o.values(): yield from walk(v)
            elif isinstance(o, list):
                for v in o: yield from walk(v)
        errs = [o for o in walk(d) if o['severity'] == 'error']
    except Exception:
        errs = [{'code': 'check output unreadable', 'message': chk.stderr[-500:]}]
    if errs:
        for e in errs[:10]: print('❌', e['code'], e.get('message', '')[:160])
        sys.exit('fix the errors before rendering')
    (videos / 'renders').mkdir(exist_ok=True)
    n = 1 + max([int(m.group(1)) for p in (videos / 'renders').glob(f'{name}_v*.mp4') if (m := re.match(rf'{re.escape(name)}_v(\d+)$', p.stem))] or [0])
    out = videos / f'renders/{name}_v{n}.mp4'
    print(f'render → {out.relative_to(videos)} …')
    run(['npx', 'hyperframes', 'render', '.', '-o', str(out), '--video-frame-format', 'png', '--quiet'], cwd=comp, check=True)
    env = env_vars()
    if c.get('max_size_mb'): env['MAXMB'] = str(c['max_size_mb'])
    subprocess.run(['bash', str(videos / 'scripts/compress.sh'), str(out)], env=env, check=True, capture_output=True)
    small = out.with_name(out.stem + '_small.mp4')
    dur = run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(out)]).stdout.strip()
    print(f'✅ {out.relative_to(videos)}  {float(dur):.1f} s  {out.stat().st_size / 1e6:.0f} MB')
    print(f'✅ {small.relative_to(videos)}  {small.stat().st_size / 1e6:.0f} MB')
    ml = c.get('max_length')
    if ml and not placeholder(ml):
        mm, ss = map(int, str(ml).split(':'))
        if float(dur) > mm * 60 + ss: print(f'⚠️ longer than max_length {ml}')


# ------------------------------------------------------------------ main
def main():
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help', 'help'):
        print(__doc__); return
    cmd, rest = a[0], a[1:]
    here = Path(rest[0]).resolve() if rest else Path.cwd()
    if cmd == 'install':
        os.execvp('bash', ['bash', str(KIT / 'setup.sh')])
    elif cmd == 'doctor':
        bad = doctor_tools()
        if rest or (here / 'inputs/video.yaml').exists():
            bad += doctor_project(here)
        print('\n' + ('All set.' if not bad else f'{bad} item(s) to fix (❌).'))
        sys.exit(1 if bad else 0)
    elif cmd == 'new':
        if not rest: sys.exit('usage: pv new <paper folder>')
        r = subprocess.run(['bash', str(KIT / 'new_video.sh'), str(here)])
        if r.returncode: sys.exit(r.returncode)
        videos = here / 'Videos'
        scan(videos)
        bad = doctor_project(videos)
        print(f'\nNext: complete {videos / "inputs/video.yaml"} (Claude asks for what is missing), then write SCRIPT.md.')
    elif cmd == 'scan':
        scan(here)
    elif cmd == 'status':
        status(here)
    elif cmd == 'render':
        render(here)
    else:
        sys.exit(f'unknown command {cmd}\n{__doc__}')


if __name__ == '__main__':
    main()
