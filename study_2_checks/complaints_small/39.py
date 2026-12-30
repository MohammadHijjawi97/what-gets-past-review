import sqlglot; print(sqlglot.__file__)
from sqlglot import exp
for body in ["METRICS a.m DIMENSIONS a.d", "FACTS a.f DIMENSIONS a.d", "METRICS a.m DIMENSIONS a.d WHERE a.d > 1"]:
    print(body, "->", sqlglot.transpile(f"SELECT * FROM SEMANTIC_VIEW(t {body})", "snowflake", "snowflake")[0])
e = exp.SemanticView(this=exp.to_table("t"), dimensions=[exp.column("d")], metrics=[exp.column("m")])
print("built:", e.sql("snowflake"))
