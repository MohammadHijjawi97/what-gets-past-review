import os, sys, unittest, importlib.util, moto
print(moto.__file__)
root = os.path.dirname(os.path.dirname(moto.__file__))
path = os.path.join(root, "tests/test_special_cases/test_custom_amis.py")
spec = importlib.util.spec_from_file_location("tca", path); t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
calls = []
for name in ("setUpClass", "tearDownClass"):
    orig = t.TestEC2CustomAMIs.__dict__.get(name)
    if orig is None: print("no", name, "in class"); continue
    def w(*a, _o=orig, _n=name):
        calls.append(_n); _o(*a); print(_n, "ran; MOTO_AMIS_PATH set:", "MOTO_AMIS_PATH" in os.environ)
    setattr(t.TestEC2CustomAMIs, name, w)
r = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(t.TestEC2CustomAMIs))
print("calls", calls, "ok", r.wasSuccessful(), "env left", "MOTO_AMIS_PATH" in os.environ)
