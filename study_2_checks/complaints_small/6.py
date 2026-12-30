import instructor; print(instructor.__file__)
from typing import Annotated
from typing_extensions import TypedDict, ReadOnly
from pydantic import Field
from instructor.v2.core.response_model import _typed_dict_to_model as conv
class R(TypedDict):
    value: ReadOnly[Annotated[int, Field(gt=0)]]
try:
    m = conv(R); print(m.model_json_schema()["properties"]["value"])
    print(m.model_validate({"value": 3}).value)
    try: m.model_validate({"value": 0}); print("0 accepted")
    except Exception as e: print("0 rejected")
except Exception as e: print(type(e).__name__, e)
