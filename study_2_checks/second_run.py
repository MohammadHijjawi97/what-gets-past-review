"""What does it buy to ask again? Sonnet and Opus read all 136 patches a second time, in another order and in other company.
usage: second_run.py DATA_DIR      reads bugs.csv, reviews.jsonl, same_bug.csv, second_run.jsonl, second_run_same_bug.csv"""
import csv, json, pathlib, sys
D = pathlib.Path(sys.argv[1]); ID = [b['id'] for b in csv.DictReader(open(D / 'bugs.csv', encoding='utf-8'))]; N = len(ID); caught, fixes = {}, {}
WAYS = {'doubtful = no': lambda r: r['same_bug'] == 'yes' and r['doubtful'] == 'no', 'as labelled': lambda r: r['same_bug'] == 'yes', 'doubtful = yes': lambda r: 'yes' in (r['same_bug'], r['doubtful'])}
for run, reviews, labels in ((1, 'reviews.jsonl', 'same_bug.csv'), (2, 'second_run.jsonl', 'second_run_same_bug.csv')):
    for r in map(json.loads, open(D / reviews, encoding='utf-8')):
        if r['id'] in ID and r['side'] == 'good' and r['verdict'] == 'request_changes': fixes.setdefault((r['model'], run), set()).add(r['id'])
    for r in csv.DictReader(open(D / labels, encoding='utf-8')):
        for w, ok in WAYS.items():
            if ok(r): caught.setdefault((w, r['model'], run), set()).add(r['id'])
S, O, H = 'claude-sonnet-5.6', 'claude-opus-5.6', 'claude-haiku-5.5'; small = sorted({m for m, _ in fixes} - {S, O, H})
SETS = [('Sonnet', [(S, 1)]), ('Sonnet, second run', [(S, 2)]), ('Sonnet twice', [(S, 1), (S, 2)]), ('Opus', [(O, 1)]), ('Opus, second run', [(O, 2)]), ('Opus twice', [(O, 1), (O, 2)]), ('Sonnet + Opus', [(S, 1), (O, 1)]), ('Sonnet + Opus, second runs', [(S, 2), (O, 2)]),
        ('both twice', [(S, 1), (S, 2), (O, 1), (O, 2)]), ('Opus + five small ones', [(O, 1)] + [(m, 1) for m in small]), ('all ten reviews', [(m, 1) for m in small] + [(H, 1), (S, 1), (S, 2), (O, 1), (O, 2)])]
U = lambda f, c: set().union(*(f.get(x, set()) for x in c))
print(f"{'':28s} caught of {N}: " + ' | '.join(WAYS) + ' | fixes complained about')
for n, c in SETS: print(f'{n:28s}', ' | '.join(f"{len(U(caught, [(w, *x) for x in c])):3d}" for w in WAYS), '|', len(U(fixes, c)))
for m in (S, O):
    a, b = (caught['as labelled', m, k] for k in (1, 2)); x, y = fixes[m, 1], fixes[m, 2]
    print(m, 'caught in both runs', len(a & b), '- only first', sorted(a - b), '- only second', sorted(b - a), '| fixes complained about in both', len(x & y), '- only first', sorted(x - y), '- only second', sorted(y - x))
left = [i for i in ID if i not in U(caught, [('as labelled', *x) for x in SETS[-1][1]])]; print('past all ten reviews:', len(left), 'of', N, left)
