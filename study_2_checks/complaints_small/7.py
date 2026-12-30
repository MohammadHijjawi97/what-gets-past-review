import instructor; print(instructor.__file__)
from typing import Annotated, Any, cast
from typing_extensions import TypedDict, ReadOnly
from pydantic import Field
from instructor.v2.core.response_model import _typed_dict_to_model as conv
for ann in (Annotated[int, Field(gt=0)], ReadOnly[Annotated[int, Field(gt=0)]]):
    try:
        m = conv(cast(Any, TypedDict)("R", {"_id": ann}))
        print(list(m.model_fields), m.model_json_schema()["properties"])
        try: m.model_validate({"_id": 0}); print("0 accepted")
        except Exception: print("0 rejected")
    except Exception as e: print(type(e).__name__, str(e)[:200])
