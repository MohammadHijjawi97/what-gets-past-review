import sqlglot; print(sqlglot.__file__)
for body in ["FACTS a.f METRICS a.m", "DIMENSIONS a.d FACTS a.f METRICS a.m", "METRICS a.m DIMENSIONS a.d FACTS a.f", "FACTS a.f DIMENSIONS a.d"]:
    q = f"SELECT * FROM SEMANTIC_VIEW(t {body})"
    print(body, "->", sqlglot.transpile(q, "snowflake", "snowflake")[0])
