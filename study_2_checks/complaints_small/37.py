import sqlglot; print(sqlglot.__file__)
from sqlglot.dialects.doris import Doris
cls = Doris.jsonpath_tokenizer_class
print("class used:", cls.__qualname__, "COLON" in {t.name for t in cls.VAR_TOKENS})
print(sqlglot.transpile("""SELECT GET_JSON_STRING('{"k:v":1}', '$.k:v')""", "doris", "doris")[0])
