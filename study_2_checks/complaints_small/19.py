import narwhals as nw, pyarrow as pa
print(nw.__file__)
s = nw.from_native(pa.chunked_array([[1, 2, 3, 4]]), series_only=True)
for idx in ([1, 1], [0, 0, 0, 2], [-1, 3, 1]):
    try: print(idx, s.scatter(idx, 9).to_list())
    except Exception as e: print(idx, type(e).__name__, e)
