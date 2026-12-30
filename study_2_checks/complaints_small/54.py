import faker.providers.isbn.isbn as m
print(m.__file__)
for a in [("978","84","","123456789"), ("978","84","1234567",""), ("978","84","12","3456789"), ("978","","12","345678901")]:
    x = m.ISBN13(*a); y = m.ISBN10(*a[1:])
    print(a, "isbn13", x.check_digit, repr(x.format("-")), "isbn10", y.check_digit, repr(y.format("-")))
