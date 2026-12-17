"""Shared helpers for the weekly data refresh."""
import json, re, subprocess, time, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = 'Mozilla/5.0 (compatible; overwatch-counter-sheet weekly refresh; +https://github.com/eturnerhub/overwatch-counter-sheet)'

def heroes():
    """Hero names the page knows about, read from the template's HEROES list."""
    t = (ROOT / 'src/template.html').read_text(encoding='utf-8')
    return re.findall(r"\{n:'((?:[^'\\]|\\.)*)',r:'[TDS]'", t)

def get(url, tries=3):
    for i in range(tries):
        r = subprocess.run(['curl', '-sS', '-L', '-m', '40', '-A', UA, url], capture_output=True, text=True)
        if r.returncode == 0 and len(r.stdout) > 1000:
            return r.stdout
        time.sleep(5 * (i + 1))
    raise SystemExit(f'Could not fetch {url}: {r.stderr.strip()[:200]}')

def mark_updated(key):
    p = ROOT / 'data/updated.json'
    d = json.loads(p.read_text()) if p.exists() else {}
    d[key] = datetime.date.today().isoformat()
    p.write_text(json.dumps(d, indent=1) + '\n')

def write_json(name, obj):
    (ROOT / 'data' / name).write_text(json.dumps(obj, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
