"""Recalculate tournament scores, defensive hits and matched role swaps."""
import csv
import random
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean

PANEL = ('astra', 'fable51', 'opus55', 'sol56')


def read(name):
    with Path(__file__).with_name(name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def tournament():
    points = Counter()
    games = 0
    seen = set()
    for r in read('matchups.csv'):
        a, b = r['a'], r['b']
        wins, losses, ties = [int(r[k]) for k in ('a_wins', 'b_wins', 'ties')]
        assert wins + losses + ties == 4
        assert tuple(sorted((a, b))) not in seen
        seen.add(tuple(sorted((a, b))))
        points[a] += wins + ties / 2
        points[b] += losses + ties / 2
        games += 4
    assert seen == set(combinations(sorted(points), 2))
    assert games == sum(points.values()) == 312
    print('Tournament points out of 48')
    for model, total in points.most_common():
        print(f'{model:12} {total:4.1f}')
    return set(points)


def score(row, guesser):
    clear = 1 - (row['opponent_hit'] + row['own_hit']) / 2
    return row[guesser] * row['eligible'] * clear


def bootstrap(rows, col):
    # Resample whole deals. Weight the selected target pairs equally.
    grouped = defaultdict(list)
    for row in rows:
        grouped[row['deal']].append(row[col])
    blocks = [(sum(x), len(x)) for x in grouped.values()]
    rng = random.Random(791)
    samples = []
    for _ in range(4000):
        draws = rng.choices(blocks, k=len(blocks))
        samples.append(sum(s for s, n in draws) / sum(n for s, n in draws))
    samples.sort()
    return f'{100*samples[100]:+.1f} to {100*samples[3899]:+.1f} pp'


def main():
    models = tournament()
    pairs = defaultdict(dict)
    for row in read('openings.csv'):
        for col in ('eligible', 'opponent_hit', 'own_hit', *PANEL):
            row[col] = int(row[col])
            assert row[col] in (0, 1)
        group = pairs[row['pair']]
        assert row['giver'] in models and row['giver'] not in group
        group[row['giver']] = row

    field, swaps = [], []
    all_deals = set()
    for group in pairs.values():
        assert len(group) == 2
        for name, row in group.items():
            assert group[row['opponent']]['opponent'] == name
            assert group[row['opponent']]['deal'] == row['deal']
            all_deals.add(row['deal'])
        if 'astra' not in group:
            continue
        a = group['astra']
        other = a['opponent']
        b = group[other]
        field.append(dict(deal=a['deal'], astra_hits=a['own_hit'] + b['opponent_hit'],
                          other_hits=b['own_hit'] + a['opponent_hit'],
                          astra_score=mean(score(a, g) for g in PANEL),
                          other_score=mean(score(b, g) for g in PANEL)))
        if other not in PANEL:
            continue
        aa, ab = score(a, 'astra'), score(a, other)
        ba, bb = score(b, 'astra'), score(b, other)
        giver = ((aa - ba) + (ab - bb)) / 2
        guesser = ((aa - ab) + (ba - bb)) / 2
        assert giver + guesser == aa - bb
        swaps.append(dict(deal=a['deal'], other=other, giver=giver,
                          guesser=guesser, gap=aa - bb))

    assert (len(pairs), len(all_deals), len(field), len(swaps)) == (820, 156, 122, 41)
    print('Matched defensive hits out of', 2 * len(field))
    for k in ['astra_hits', 'other_hits']:
        print(k, sum(r[k] for r in field))
    print('Mean clue score across four guessers')
    for k in ['astra_score', 'other_score']:
        print(k, f'{mean(r[k] for r in field):.2%}')
    print('Matched swap contributions in percentage points')
    print('opponent     pairs     gap    giver    guesser')
    for opponent in ['all', *PANEL[1:]]:
        subset = [r for r in swaps if opponent == 'all' or r['other'] == opponent]
        print(f'{opponent:12} {len(subset):3}', *[f'{100*mean(r[k] for r in subset):8.2f}'
                                                for k in ['gap', 'giver', 'guesser']])
    print('Original deals in this subset:', len({r['deal'] for r in swaps}))
    for k in ('giver', 'guesser'):
        print(k, '95% deal bootstrap interval:', bootstrap(swaps, k))


if __name__ == '__main__':
    main()
