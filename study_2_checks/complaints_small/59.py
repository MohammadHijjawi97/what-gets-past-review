import tempfile, pathlib, yaml, llm.default_plugins.openai_models as m
print(m.__file__)
rec = {"model_id": "x", "model_name": "y", "api_base": "http://localhost"}
for s in ["- model_id: a\n", "  - model_id: a\n", "[{model_id: a}]\n", "[]\n", "", "# c\n", "--- \n- model_id: a\n...\n",
          "&a\n- model_id: a\n", "!!seq\n- model_id: a\n", "- []\n", "-\n", "[\n]\n# x\n", "[ ]  # c\n", "  [{model_id: a},]\n"]:
    p = pathlib.Path(tempfile.mkdtemp()) / "m.yaml"; p.write_text(s)
    try:
        m._append_extra_model(p, rec); out = p.read_text()
        try: v = yaml.safe_load(out); res = "ok n=%d" % len(v)
        except Exception as e: res = "BADYAML " + repr(out)
    except BaseException as e: res = type(e).__name__ + " " + str(e)[:80]
    print(repr(s), "->", res)
print("BlockSequenceStartToken", yaml.BlockSequenceStartToken)
