import itertools, re, icalendar.parser.content_line as m
print(m.__file__)
f = m._strip_ows_around_delimiters
for s in ["X ; ; Y", "X  ;\t; Y", ";X=1 ; ; Y = 2 ;", "a = = b"]:
    print(repr(s), "->", repr(f(s)))
old = re.compile(r"[ \t]*([;=])[ \t]*")
n = bad = 0
for l in range(1, 9):
    for t in itertools.product(" \t;=X", repeat=l):
        s = "".join(t); n += 1
        if " " in s or "\t" in s: bad += f(s) != old.sub(r"\1", s).strip()
print("strings", n, "differences from old regex", bad)
from icalendar.parser import Contentline
print(Contentline("SUMMARY;X=1 ; ; Y=2:v", strict=False).parts())
