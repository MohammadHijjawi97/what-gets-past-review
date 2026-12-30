import sqlfluff.core.templaters.placeholder as m
print(m.__file__)
t = m.PlaceholderTemplater(override_context={"suffix": "_s", "var": "V"})
from sqlfluff.core import FluffConfig
cfg = FluffConfig(configs={"templater": {"placeholder": {"param_style": "databricks", "suffix": "_s", "var": "V"}}}, overrides={"dialect": "databricks", "templater": "placeholder"})
for q in ["SELECT * FROM table${suffix}", "SELECT * FROM table$suffix", "WHERE col$var = 1", "SELECT a{{var}}", "SELECT x\\${var}", "SELECT ${var}"]:
    out, _ = m.PlaceholderTemplater().process(in_str=q, fname="f", config=cfg)
    print(repr(q), "->", repr(str(out)))
