"""Splits the 136 patches into batches for the large reviewer. The two sides of one bug never land in the same batch. usage: make_batches.py bugs.json OUT_DIR [SEED]      the first run used seed 68, the second 2027"""
import json, random, sys, pathlib, collections
sys.path.insert(0, '/code'); import importlib.util
src = open('/code/review.py').read(); ASK = src.split('ASK = """')[1].split('"""')[0]
B = json.load(open(sys.argv[1])); O = pathlib.Path(sys.argv[2]); K = 8; R = random.Random(int((sys.argv[3:] or [68])[0])); R.shuffle(B); G = collections.defaultdict(list); key = {}
P = collections.defaultdict(list)
for b in B: P[b['repo']].append(b)
i = 0
for repo in P:                                  # bugs of one project are spread as well
    for b in P[repo]: G[i % K].append((b, 'bad')); G[(i + K // 2) % K].append((b, 'good')); i += 1
n = 0
for k in range(K):
    R.shuffle(G[k]); t = ''
    for b, side in G[k]:
        n += 1; p = b[side]; pid = f'P{n:03d}'; key[pid] = (b['id'], side)
        t += f'\n\n######## PATCH {pid} ########\n\nProject: {b["repo"].split("_", 1)[1]}\nTitle: {p["title"]}\n\nCode changes:\n```diff\n{p["code"]}\n```\n' + (f'\nTest changes (may be cut):\n```diff\n{p["tests"]}\n```\n' if p['tests'] else '')
    (O / f'batch_{k + 1}.md').write_text(t.strip() + '\n', encoding='utf-8'); print(k + 1, len(G[k]), len(t))
json.dump(key, open(O.parent / 'big_key.json', 'w'))
for k in range(K):
    ids = [b['id'] for b, _ in G[k]]; assert len(ids) == len(set(ids))
