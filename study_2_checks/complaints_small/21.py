import narwhals as nw, pyarrow as pa, math
print(nw.__file__)
import narwhals._arrow.utils as u; print("lit defined:", hasattr(u, "lit"))
s = nw.from_native(pa.chunked_array([[[1, 2], [3], None]]), series_only=True)
for item in (1, None):
    try: print(item, s.list.contains(item).to_list())
    except Exception as e: print(item, type(e).__name__, e)
