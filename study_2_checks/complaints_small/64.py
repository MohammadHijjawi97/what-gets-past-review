import more_itertools.more as m
print(m.__file__)
R = m.numeric_range
print("len1 diff start", R(0, 1) == R(5, 6), "same start diff step", R(0, 1, 1) == R(0, 2, 5), "builtin", range(0, 1) == range(5, 6), range(0, 1, 1) == range(0, 2, 5))
print("empty hash", hash(R(0, 0)) == hash(range(0)), "len1", hash(R(3, 4)) == hash(range(3, 4)), "n", hash(R(0, 9, 2)) == hash(range(0, 9, 2)), "eq empties", R(0, 0) == R(5, 5), hash(R(0, 0)) == hash(R(5, 5)))
