import json

class LoadError(Exception):
    pass

def read_config(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise LoadError("config is not valid JSON") from exc

try:
    read_config('{"batch_size": 500')        # truncated
except LoadError as err:
    print(type(err).__name__, "-", err)
    print("cause:", type(err.__cause__).__name__)
    print("  ", err.__cause__.msg)

def implicit():
    try:
        {}["missing"]
    except KeyError:
        raise RuntimeError("lookup failed")   # no "from"

try:
    implicit()
except RuntimeError as err:
    print(err.__cause__, type(err.__context__).__name__,
          err.__suppress_context__)
