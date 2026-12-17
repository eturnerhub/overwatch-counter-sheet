"""Build app/index.html from src/template.html and the files in data/.

Run after editing the template or the data: python3 scripts/build.py
"""
import datetime, json, os, re
from common import ROOT, heroes

def main():
    t = (ROOT / 'src/template.html').read_text(encoding='utf-8')
    names = heroes(); known = set(names)
    bz = json.loads((ROOT / 'data/blizzard.json').read_text(encoding='utf-8'))
    cw = json.loads((ROOT / 'data/counterwatch.json').read_text(encoding='utf-8'))
    upd = json.loads((ROOT / 'data/updated.json').read_text())
    extra = set(bz['comp']['t']['All']) - known
    # heroes the data has but the sheet doesn't yet: left out until someone adds their guide, tips and coach notes
    for part in bz.values():
        for grp in part.values():
            for k in grp: grp[k] = {h: v for h, v in grp[k].items() if h in known}
    M = {h: {o: v for o, v in row.items() if o in known} for h, row in cw['counters'].items() if h in known}
    gaps = [h for h in names if h not in M or h not in bz['comp']['t']['All']]
    if gaps: raise SystemExit(f'Data is missing heroes the sheet has: {gaps}')
    syn = {}
    for h, rows in cw['duos'].items():
        for n, v in rows:
            if h in known and n in known:
                k = '|'.join(sorted([h, n])); syn[k] = max(syn.get(k, -99), v)
    day = datetime.date.fromisoformat(min(upd['blizzard'], upd['counterwatch']))
    short = day.strftime('%b ') + str(day.day)
    fill = {'__BZ__': bz, '__M__': M, '__SYN__': {k: syn[k] for k in sorted(syn)}}
    for k, v in fill.items():
        assert t.count(k) == 1, k
        t = t.replace(k, json.dumps(v, ensure_ascii=False, separators=(',', ':')))
    t = t.replace('__DATE_LONG__', f'{short}, {day.year}').replace('__DATE_SHORT__', short)
    assert not re.search(r'__[A-Z_]+__', t), 'unfilled slot'
    (ROOT / 'app/index.html').write_text(t, encoding='utf-8')
    note = f'Built app/index.html with data from {short}, {day.year}.'
    if extra: note += f' New in the data but not in the sheet yet: {", ".join(sorted(extra))}. Their guide, tips and coach notes need adding by hand.'
    print(note)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        open(os.environ['GITHUB_STEP_SUMMARY'], 'a').write(note + '\n')

if __name__ == '__main__':
    main()
