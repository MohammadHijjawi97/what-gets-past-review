import sys, sympy.calculus.singularities
m = sys.modules["sympy.calculus.singularities"]
from sympy import symbols, S, oo
print(m.__file__)
x = symbols("x", real=True)
for e in [S(0)**x, S(0)**(x-1), 1/(x-2), (x-2)**(1-x)]:
    try: print(e, "->", m.singularities(e, x))
    except Exception as ex: print(e, "->", type(ex).__name__, ex)
