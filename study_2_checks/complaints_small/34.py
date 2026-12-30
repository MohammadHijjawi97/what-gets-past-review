import sqlglot; print(sqlglot.__file__)
for q in ["SELECT GET_JSON_STRING('{}')", "SELECT GET_JSON_STRING()", "SELECT GET_JSON_STRING('{}', '$.a')", "SELECT GET_JSON_STRING('{}', '$.a', 'x')"]:
    try: print(q, "->", sqlglot.transpile(q, "doris", "doris")[0])
    except Exception as e: print(q, "->", type(e).__name__, str(e).splitlines()[0])
