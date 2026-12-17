"""Win and pick rates from Blizzard's hero stats page: controller players, Americas, every rank and map.

Writes data/blizzard.json only if every page came back with every hero the sheet knows.
"""
import html, json, re, time, unicodedata
from common import heroes, get, mark_updated, write_json

MAPS = ['Antarctic Peninsula', 'Busan', 'Ilios', 'Lijiang Tower', 'Nepal', 'Oasis', 'Samoa', 'Circuit Royal', 'Dorado', 'Grímsvötn',
        'Havana', 'Junkertown', 'Rialto', 'Route 66', 'Shambali Monastery', 'Watchpoint: Gibraltar', 'Aatlis', 'New Junk City', 'Suravasa',
        'Blizzard World', 'Eichenwalde', 'Hollywood', "King's Row", 'Midtown', 'Neon Junction', 'Numbani', 'Paraíso', 'Colosseo',
        'Esperança', 'New Queen Street', 'Runasapi']
TIERS = ['All', 'Bronze', 'Silver', 'Gold', 'Platinum', 'Emerald', 'Diamond', 'Master', 'Grandmaster']
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower().replace("'", '')).strip('-')

def main():
    known = set(heroes())
    jobs = ([('comp', '1', t, None) for t in TIERS] + [('comp', '1', 'All', m) for m in MAPS] +
            [('qp', '0', 'All', None)] + [('qp', '0', 'All', m) for m in MAPS])
    out = {'comp': {'t': {}, 'm': {}}, 'qp': {'t': {}, 'm': {}}}
    for mode, rq, tier, mp in jobs:
        url = f'https://overwatch.blizzard.com/en-us/rates/?input=Console&map={slug(mp) if mp else "all-maps"}&region=Americas&role=All&rq={rq}&tier={tier}'
        m = re.search(r'allrows="([^"]*)"', get(url))
        if not m: raise SystemExit(f'No hero table on {url}')
        rows = {r['cells']['name']: [r['cells']['winrate'], r['cells']['pickrate']] for r in json.loads(html.unescape(m.group(1)))}
        missing = known - set(rows)
        if missing: raise SystemExit(f'{mode} {tier} {mp or "all maps"}: missing {sorted(missing)}')
        bad = [h for h, v in rows.items() if not all(isinstance(x, (int, float)) for x in v)]
        if bad: raise SystemExit(f'{mode} {tier} {mp}: bad numbers for {bad}')
        rows = {h: rows[h] for h in sorted(rows)}
        if mp: out[mode]['m'][mp] = rows
        else: out[mode]['t'][tier] = rows
        print(mode, tier, mp or 'all maps', len(rows), flush=True)
        time.sleep(1.5)
    write_json('blizzard.json', out)
    mark_updated('blizzard')

if __name__ == '__main__':
    main()
