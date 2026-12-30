import kombu.utils.functional as m
print(m.__file__)
for keys in [[("a", 1)], [("a", 1), ("b", 2), ("c", 3)]]:
    src = m.LRUCache(10); src.update(dict(keys))
    dst = m.LRUCache(10)
    try:
        dst.update(src); print(len(keys), "->", dict(dst.data), "source order", list(src.data))
    except BaseException as e:
        print(len(keys), "->", type(e).__name__, e)
