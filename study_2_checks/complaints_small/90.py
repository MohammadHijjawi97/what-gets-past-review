import sqlglot, sqlglot.parsers.clickhouse as m
print(m.__file__)
for q in ["SELECT groupConcat(', ', 10)(part_name) FROM t", "SELECT groupConcat(part_name, ', ', 10) FROM t", "SELECT groupConcat(part_name) FROM t",
          "SELECT GROUP_CONCAT(part_name) FROM t", "SELECT groupConcat(DISTINCT part_name) FROM t", "SELECT GROUP_CONCAT(DISTINCT part_name, ', ') FROM t",
          "SELECT GROUP_CONCAT(', ')(DISTINCT part_name) FROM t"]:
    try:
        e = sqlglot.parse_one(q, read="clickhouse"); g = e.find(sqlglot.exp.GroupConcat)
        print(q, "->", e.sql("clickhouse"), "| this=", g.this.sql() if g else None, "sep=", g.args.get("separator") if g is None else (g.args.get("separator").sql() if g.args.get("separator") else None))
    except Exception as ex: print(q, "->", type(ex).__name__, str(ex)[:80])
