import pickle, packaging.requirements as m
print(m.__file__)
for text in ["foo", "foo>=1,<2"]:
    for top in [None, True, False]:
        r = m.Requirement(text); r.specifier.prereleases = top
        q = pickle.loads(pickle.dumps(r))
        print(text, top, "-> state", r.__getstate__()[1:], "restored", q.specifier._prereleases, [s._prereleases for s in q.specifier])
