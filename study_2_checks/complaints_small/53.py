from faker import Faker
import faker.providers.isbn.es_ES as m
print(m.__file__)
r = m.Provider.rules
print("eans", list(r), "groups", {k: list(v) for k, v in r.items()})
f = Faker("es_ES"); Faker.seed(1)
bad = 0; groups = {}
for _ in range(20000):
    s = f.isbn13(); p = s.split("-"); d = s.replace("-", "")
    ok = len(d) == 13 and sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(d)) % 10 == 0
    bad += not ok
    groups[p[0] + "-" + p[1]] = groups.get(p[0] + "-" + p[1], 0) + 1
print("invalid", bad, "prefixes", groups)
