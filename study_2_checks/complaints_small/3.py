import griffe; print(griffe.__file__)
from griffe import temporary_visited_package as pkg_
files = {"__init__.py": "", "impl.py": "def f(): ...\ndef g(): ...\ndef _h(): ...\n",
 "base.py": "from pkg.impl import f, g, _h\nclass Base:\n    def m(self): ...\n    def _p(self): ...\n    a = f\n    from pkg.impl import g\n",
 "sub.py": "from pkg.base import Base\nclass Sub(Base): ...\nclass SubSub(Sub): ...\n"}
def show(label, p):
    for cls in ("sub.Sub", "sub.SubSub"):
        for n, m in p[cls].inherited_members.items():
            b = p["base.Base"].members[n]
            print(label, cls, n, "base.public", b.public, "inh.public", m.public, "| is_public base", b.is_public, "inh", m.is_public)
with pkg_("pkg", files) as p:
    show("plain", p)
    p["base.Base"].members["g"].public = True
    show("base alias public=True", p)
    p["base.Base"].members["g"].public = None
    p["impl.g"].public = False
    show("final target public=False", p)
