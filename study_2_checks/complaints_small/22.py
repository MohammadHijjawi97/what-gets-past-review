import narwhals as nw, pyarrow as pa
print(nw.__file__)
df = nw.from_native(pa.table({"a": list(range(10))}), eager_only=True)
for kw in ({"n": 3}, {"n": 3, "with_replacement": True}, {"fraction": 0.5}, {"n": 0}):
    try: print(kw, df.sample(seed=1, **kw)["a"].to_list())
    except Exception as e: print(kw, type(e).__name__, e)
