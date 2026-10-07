import os, re

# A config file someone is about to commit (values are fake)
config = """\
db_host = wh.example.com
db_user = loader
db_password = hunter2-not-real
api_key = AKIAIOSFODNN7EXAMPLE
timeout_s = 30
"""
PATTERNS = [r"(?i)(password|secret|token)\s*=\s*\S+",
            r"\bAKIA[0-9A-Z]{16}\b"]      # an access-key shape
for n, line in enumerate(config.splitlines(), 1):
    if any(re.search(p, line) for p in PATTERNS):
        print(f"line {n}: possible secret -> block the commit")

class Secret(str):
    """A string that never shows its value in logs or repr."""
    def __repr__(self):
        return "Secret('****')"
    __str__ = __repr__
    def __format__(self, spec):          # f-strings too
        return repr(self)

# Demo only: in production the deploy injects this.
os.environ.setdefault("DB_PASSWORD", "hunter2-not-real")
password = Secret(os.environ["DB_PASSWORD"])
print("connecting with", password, {"password": password})
print(f"as f-string: {password}")
print("value still usable:", len(password) == 16)
