# needs a stub src/<pkg>/version.py in the checkout (generated file, absent from a plain worktree)
import sys; sys.path.append(__file__.rsplit("/", 1)[0]); from ve import *
go({"client-cert": "/tmp/ss_small1/no-such.pem"})
