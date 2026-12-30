import networkx as nx, networkx.convert as m
print(m.__file__)
for edges in [[(0, 1), "", (2, 3)], [(0, 1), (1,), (2, 3)], [(0, 1), (1, 2, "ab"), (2, 3)], [(0, 1), 5, (2, 3)]]:
    for kind, d in [("iter", iter(edges)), ("list", edges)]:
        try: G = nx.Graph(d); print(edges, kind, "-> graph", list(G.edges))
        except Exception as e: print(edges, kind, "->", type(e).__name__, str(e)[:70])
import pytest, os
os.chdir(os.path.dirname(os.path.dirname(m.__file__)))
pytest.main(["-q", "-p", "no:cacheprovider", "networkx/tests/test_convert.py", "-k", "edgelist_iterator"])
