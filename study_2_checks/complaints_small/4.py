import json
import instructor; print(instructor.__file__)
from pydantic import BaseModel
from instructor.batch.processor import BatchProcessor
class M(BaseModel): a: int
p = BatchProcessor("openai/gpt-4o-mini", M)
for err, status in [(5, None), (True, 200), (5, 400), ({"message": "boom", "type": "t"}, 400)]:
    d = {"custom_id": "c", "error": err, "response": None if status is None else {"status_code": status, "body": {}}}
    r = p.parse_results(json.dumps(d))[0]
    print(repr(err), status, "->", r.error_type, "|", r.error_message)
