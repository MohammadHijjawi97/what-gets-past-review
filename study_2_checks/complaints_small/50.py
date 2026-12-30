import io, babel.messages.extract as ex
print(ex.__file__)
for src in ['_(f"a" b"b")', '_(b"a" f"b")', '_(f"a" rb"b")', '_(f"a" "b")', '_(f"{b\'x\'}")', '_(f"a{1}" "c")']:
    try:
        print(repr(src), [m[1] for m in ex.extract('python', io.BytesIO(src.encode()), {'_':None}, [], {})])
    except BaseException as e:
        print(repr(src), type(e).__name__, e)
for v in ['f"a" b"b"', 'b"a"']:
    try: print("direct", repr(v), repr(ex._parse_python_string(v, "utf-8", 0)))
    except BaseException as e: print("direct", repr(v), type(e).__name__, e)
