import sqlglot; print(sqlglot.__file__)
for p in ["$[0]", "$.a[1]", "$[-1]", "$.1", "$.a[*].b", "$[1:3]", "$.a[#-1]", "$[0].a.2", "$.a1", "$[last]"]:
    q = f"SELECT GET_JSON_STRING(x, '{p}'), JSON_EXTRACT(x, '{p}'), 1 + 2 AS n FROM t"
    try: print(p, "->", sqlglot.transpile(q, "doris", "duckdb")[0])
    except Exception as e: print(p, "->", type(e).__name__, str(e).splitlines()[0])
