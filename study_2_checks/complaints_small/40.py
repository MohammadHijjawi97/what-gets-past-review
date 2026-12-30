import sqlglot; print(sqlglot.__file__)
for body in ["DIMENSIONS", "DIMENSIONS METRICS a.m", "dimensions a.d metrics a.m", "METRICS a.m", "METRICS a.dimensions DIMENSIONS a.d", "WHERE a.x = 1", ""]:
    try:
        e = sqlglot.parse_one(f"SELECT * FROM SEMANTIC_VIEW(dimensions {body})", "snowflake")
        v = list(e.find_all(sqlglot.exp.SemanticView))[0]
        print(repr(body), v.args.get("dimensions_first"), "->", e.sql("snowflake"))
    except Exception as ex: print(repr(body), type(ex).__name__, str(ex).splitlines()[0])
