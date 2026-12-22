"""Rebuild ElectoralScope with Python 3.10+ and the standard library."""
from pathlib import Path
from collections import defaultdict
from statistics import mean, correlation, median
import csv, json, random, re, sqlite3
from typing import TypedDict


class Seat(TypedDict):
    id: int
    state: str
    pc: int
    seat: str
    electors: int
    voters: int
    turnout: float
    valid: int
    winner: int
    runner: int
    margin: int
    gap: float
    previous: float | None
    change: float | None


ROOT = Path(__file__).resolve().parent


def read(year, size):
    with (ROOT / f'{year}.csv').open(encoding='utf-8-sig') as source:
        rows = list(csv.DictReader(source))
    if [int(r['id']) for r in rows] != list(range(1, size+1)):
        raise ValueError(f'Incomplete or reordered ECI series for {year}')
    return rows


def key(r):
    return r['state'], re.sub('[^a-z]', '', r['seat'].lower().split('(')[0])


def prepare():
    old = read(2019, 543)
    prior = {key(r): float(r['turnout']) for r in old}
    assert len(prior) == 543 and all(0 < t <= 100 for t in prior.values())
    rows = read(2024, 542)
    assert len({key(r) for r in rows}) == len({(r['state'],r['pc']) for r in rows}) == 542
    seats: list[Seat] = []
    for raw in rows:
        r = Seat(
            id=int(raw['id']), state=raw['state'], pc=int(raw['pc']), seat=raw['seat'],
            electors=int(raw['electors']), voters=int(raw['voters']), turnout=float(raw['turnout']),
            valid=int(raw['valid']), winner=int(raw['winner']), runner=int(raw['runner']),
            margin=int(raw['margin']), gap=0.0, previous=None, change=None,
        )
        seats.append(r)
        assert 0 < r['runner'] < r['winner'] <= r['valid'] <= r['voters'] <= r['electors'], r
        assert r['winner'] - r['runner'] == r['margin'], r
        assert abs(100*r['voters']/r['electors']-r['turnout']) < .0051, r
        r['gap'] = 100*r['margin']/r['valid']
        # Avoid comparisons across delimitation or reorganized territories.
        skip = r['state'] in {'Assam','Jammu & Kashmir','Ladakh','Dadra and Nagar Haveli and Daman and Diu'}
        r['previous'] = None if skip else prior.get(key(r))
        r['change'] = round(r['turnout']-r['previous'],2) if r['previous'] else None
    return seats


def within(rows, trials=4999):
    groups = defaultdict(list)
    for r in rows:
        groups[r['state']].append(r)
    x, y, blocks = [], [], []
    for group in groups.values():
        if len(group) < 2:
            continue
        mx, my = [mean(r[k] for r in group) for k in ('turnout','gap')]
        x.extend(r['turnout']-mx for r in group)
        blocks.append([r['gap']-my for r in group])
        y.extend(blocks[-1])
    # State fixed effects via within-state centering. Permuting y preserves its norm.
    observed = sum(a*b for a,b in zip(x,y))
    slope = observed/sum(a*a for a in x)
    rng = random.Random(2024)
    exceed = 0
    for _ in range(trials):
        for block in blocks:
            rng.shuffle(block)
        shuffled = (v for block in blocks for v in block)
        exceed += abs(sum(a*b for a,b in zip(x,shuffled))) >= abs(observed)-1e-9
    return len(x), slope, (1+exceed)/(1+trials)


def build():
    rows = prepare()
    with sqlite3.connect(ROOT/'elections.sqlite') as db:
        db.executescript('DROP TABLE IF EXISTS seats; CREATE TABLE seats (id INTEGER PRIMARY KEY,state TEXT,pc INTEGER,seat TEXT,electors INTEGER,voters INTEGER,turnout REAL,valid INTEGER,winner INTEGER,runner INTEGER,margin INTEGER,gap REAL,previous REAL,change REAL, UNIQUE(state,pc));')
        db.executemany('INSERT INTO seats VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)',[tuple(r.values()) for r in rows])
        result = db.execute((ROOT/'states.sql').read_text())
        with (ROOT/'states.csv').open('w',newline='') as f:
            writer = csv.writer(f)
            writer.writerow([c[0] for c in result.description])
            writer.writerows(result)
    with (ROOT/'seats.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    n,b,p = within(rows)
    changes = [r['change'] for r in rows if r['change'] is not None]
    rho = correlation([r['turnout'] for r in rows],[r['gap'] for r in rows])
    print(f"Matched seats: {len(changes)} | Turnout declines: {sum(c<0 for c in changes)}")
    print(f"Median change: {median(changes):.3f} pp | National correlation: {rho:.4f}")
    print(f"Within-state N: {n} | Slope: {b:.4f} | Permutation p: {p:.4f}")
    template = ROOT/'template.html'
    if template.exists():
        (ROOT/'dashboard.html').write_text(template.read_text(encoding='utf8').replace('__DATA__',json.dumps(rows).replace('<',r'\u003c')),encoding='utf8')


if __name__ == '__main__':
    build()

