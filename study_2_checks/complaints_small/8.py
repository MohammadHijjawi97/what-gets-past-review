import kombu.utils.text as t; print(t.__file__)
for s in ["4.0.0-rc.1+build.5", "4.0.0-rc.1", "4.0.0+build.5"]:
    try: print(s, tuple(t.version_string_as_tuple(s)))
    except Exception as e: print(s, type(e).__name__, e)
