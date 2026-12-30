import sqlalchemy as sa, alembic.ddl.base as b
from alembic.operations import Operations
from alembic.migration import MigrationContext
from sqlalchemy.dialects import postgresql, mysql, sqlite, mssql, oracle
print(b.__file__)
import io
for name in ["postgresql","mysql","sqlite","mssql","oracle"]:
    for opts in [{}, {"ondelete":"CASCADE","onupdate":"CASCADE","deferrable":True,"initially":"DEFERRED"}, {"match":"FULL"}]:
        buf=io.StringIO()
        ctx=MigrationContext.configure(dialect_name=name, opts={"as_sql":True,"output_buffer":buf})
        try:
            Operations(ctx).add_column("t", sa.Column("x", sa.Integer, sa.ForeignKey("u.id", **opts)), inline_references=True)
            print(name, opts, buf.getvalue().strip())
        except Exception as e:
            print(name, opts, type(e).__name__, e)
