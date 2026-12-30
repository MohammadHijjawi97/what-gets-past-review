import os, tempfile, sqlite_utils; print(sqlite_utils.__file__)
from sqlite_utils.cli import cli
from click.testing import CliRunner
d = tempfile.mkdtemp(prefix="ss_su_")
open(d + "/migrations.py", "w").write('''from sqlite_utils import Migrations
m = Migrations("my_set")
@m()
def one(db): db["one"].insert({"a": 1})
@m()
def two(db): db["two"].insert({"a": 1})
''')
for v in ["my_set", "two"]:
    db = f"{d}/{v}.db"
    r = CliRunner().invoke(cli, ["migrate", db, d + "/migrations.py", "--stop-before", v])
    print(v, r.exit_code, r.output.strip(), sorted(sqlite_utils.Database(db).table_names()))
