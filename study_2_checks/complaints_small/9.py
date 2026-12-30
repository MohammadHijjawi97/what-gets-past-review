import kombu.utils.text as t; print(t.__file__)
for s in ["4.0.0", "3.3.1a3", "5.6", "3.12.1.a3.40c32"]:
    try: print(s, repr(s.partition('+')[0]), tuple(t.version_string_as_tuple(s)))
    except Exception as e: print(s, type(e).__name__, e)
