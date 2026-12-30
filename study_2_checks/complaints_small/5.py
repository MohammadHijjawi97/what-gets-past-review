import instructor; print(instructor.__file__)
from typing import Annotated
from typing_extensions import TypedDict, ReadOnly
from pydantic import Field
from instructor.v2.core.response_model import _typed_dict_to_model as conv
class R(TypedDict):
    a: Annotated[int, Field(gt=0), Field(lt=10)]
    b: ReadOnly[str]
try:
    m = conv(R); print(m.model_fields["a"].annotation, m.model_json_schema()["properties"])
except Exception as e: print(type(e).__name__, e)
