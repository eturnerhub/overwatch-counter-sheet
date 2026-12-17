"""Counter ratings and best duo partners from Counterwatch, for every hero the sheet knows.

counters[target][other] = how hard `other` beats `target` (Counterwatch's counter rating).
duos[hero] = [[partner, % above expected], ...] from the hero's best-duos page.
Writes data/counterwatch.json only if every hero came back complete.
"""
import html as H, re, time
from common import heroes, get, mark_updated, write_json

norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower().replace('ö', 'o').replace('ú', 'u'))

def text(h):
    body = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S)
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', body))).replace('\u2212', '-')

def main():
    names = heroes(); byslug = {norm(n): n for n in names}
    idx = get('https://www.counterwatch.gg/stats/overwatch/counters')
    slugs = {byslug[norm(s)]: s for s in set(re.findall(r'href="/stats/overwatch/counters/([a-z0-9-]+)"', idx)) if norm(s) in byslug}
    missing = set(names) - set(slugs)
    if missing: raise SystemExit(f'No Counterwatch page for {sorted(missing)}')
    counters, duos = {}, {}
    for me in names:
        s = slugs[me]
        row = {}
        for li in re.findall(r'<li[^>]*>(.*?)</li>', get('https://www.counterwatch.gg/stats/overwatch/counters/' + s), re.S):
            m = re.search(r'href="/stats/overwatch/heroes/([^"]+)"', li)
            other = m and byslug.get(norm(m.group(1)))
            if not other: continue
            t = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', li))).replace('\u2212', '-')
            v = re.search(r'(?<![\w.])([+-]\d+\.\d)(?![\d%])', t)
            if v: row[other] = float(v.group(1))
            elif '±0.0' in t: row[other] = 0.0
        gap = set(names) - set(row) - {me}
        if gap: raise SystemExit(f'{me}: no counter rating against {sorted(gap)}')
        counters[me] = row
        time.sleep(1.0)
        t = text(get('https://www.counterwatch.gg/stats/overwatch/best-duos/' + s))
        rows = []
        for m in re.finditer(r'([+-]\d+\.\d)% above expected Best with ', t):
            pre = t[:m.start()].rstrip()
            n = max([x for x in names if pre.endswith(' ' + x)], key=len, default=None)
            if n and n not in [r[0] for r in rows]: rows.append([n, float(m.group(1))])
        if len(rows) < 6: raise SystemExit(f'{me}: only {len(rows)} duo partners found')
        duos[me] = rows
        print(me, len(row), len(rows), flush=True)
        time.sleep(1.0)
    write_json('counterwatch.json', {'counters': counters, 'duos': duos})
    mark_updated('counterwatch')

if __name__ == '__main__':
    main()
