import narwhals as nw, pandas as pd
print(nw.__file__)
for label, nat in [("range", pd.Series([1, 2, 3])), ("str index", pd.Series([1, 2, 3], index=list("abc"))),
                   ("int index", pd.Series([1, 2, 3], index=[10, 20, 30])), ("pyarrow dtype", pd.Series([1, 2, 3], dtype="int64[pyarrow]", index=[5, 6, 7])),
                   ("nullable", pd.Series([1, 2, 3], dtype="Int64"))]:
    s = nw.from_native(nat, series_only=True)
    for idx, val in [([-1], [9]), ([-3, -1], 9)]:
        try: print(label, idx, s.scatter(idx, val).to_list())
        except Exception as e: print(label, idx, type(e).__name__, e)
