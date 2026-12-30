import narwhals as nw, pyarrow as pa, pandas as pd, polars as pl
print(nw.__file__)
for name, nat in [("pyarrow", pa.chunked_array([[1, 2, 3]])), ("pandas", pd.Series([1, 2, 3])), ("polars", pl.Series([1, 2, 3]))]:
    s = nw.from_native(nat, series_only=True)
    for label, idx, val in [("empty list", [], []), ("empty typed", s.filter(s > 99), s.filter(s > 99))]:
        try: print(name, label, s.scatter(idx, val).to_list())
        except Exception as e: print(name, label, type(e).__name__, str(e)[:150])
