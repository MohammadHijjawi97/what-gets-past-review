import poetry.utils.authenticator as a; print(a.__file__)
from poetry.config.config import Config
from cleo.io.null_io import NullIO
x = a.Authenticator(Config(use_environment=False), NullIO())
print("before add", sorted(x.configured_repositories))
x.add_repository("mine", "https://mine.example/simple/")
print("after add", sorted(x.configured_repositories), x.configured_repositories is x.configured_repositories)
print("lookup", x.get_repository_config_for_url("https://mine.example/simple/x").name)
y = a.Authenticator(Config(use_environment=False), NullIO())
y.add_repository("first", "https://f.example/simple/"); print("add first access", sorted(y.configured_repositories))
