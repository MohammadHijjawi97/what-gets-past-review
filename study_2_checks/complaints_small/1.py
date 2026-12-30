import os, re
from faker import Faker
import faker; print(faker.__file__)
from faker.providers.person.zh_CN import Provider as P
print("has last_names:", hasattr(P, "last_names"), len(P.last_names))
f = Faker("zh_CN"); Faker.seed(1)
bad = 0
for _ in range(3000):
    o = f.credit_card_full("unionpay").split("\n")[1]
    bad += not any(o.startswith(l) for l in P.last_names)
print("owners not starting with a last name:", bad)
