"""Turns the batch answers of a hosted reviewer into the same format as the local ones. usage: big_import.py KEY.json BATCH_DIR MODEL_NAME OUT.jsonl"""
import glob, json, sys
K = json.load(open(sys.argv[1])); R = {}
for f in sorted(glob.glob(sys.argv[2] + '/*.jsonl')):
    for l in open(f, encoding='utf-8'):
        if l.strip(): x = json.loads(l); assert x['patch'] not in R; R[x['patch']] = x
assert set(R) == set(K), (len(R), set(K) - set(R))
with open(sys.argv[4], 'w', encoding='utf-8', newline='\n') as f:
    for p in sorted(R):
        x = R[p]; i, s = K[p]; assert x['verdict'] in ('approve', 'request_changes')
        f.write(json.dumps(dict(id=i, side=s, model=sys.argv[3], verdict=x['verdict'], bugs=[b for b in x['bugs'] if isinstance(b, dict)][:5] if x['verdict'] == 'request_changes' else [], patch=p), ensure_ascii=False) + '\n')
print(sys.argv[3], len(R))
