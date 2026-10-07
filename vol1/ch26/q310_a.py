import io
from fastavro import parse_schema
from fastavro import schemaless_reader as read
from fastavro import schemaless_writer as write

def rec(*fields):
    return parse_schema({"type": "record", "name": "Order",
                         "fields": list(fields)})

ID = {"name": "id", "type": "int"}
STATUS = {"name": "status", "type": "string"}
v1 = rec(ID, STATUS)
v2 = rec(ID, STATUS, {"name": "channel", "type": "string",
                      "default": "web"})   # added, with default
v2_no_default = rec(ID, STATUS, {"name": "channel",
                                 "type": "string"})
v2_renamed = rec(ID, {"name": "state", "type": "string",
                      "aliases": ["status"]})
v2_long = rec({"name": "id", "type": "long"}, STATUS)

def resolve(writer, reader, value):
    buf = io.BytesIO(); write(buf, writer, value); buf.seek(0)
    try:
        return read(buf, writer, reader)
    except Exception as e:
        return f"ERROR {type(e).__name__}"

old = {"id": 1, "status": "PAID"}
new = {"id": 2, "status": "PAID", "channel": "app"}
print("new reader/old: ", resolve(v1, v2, old))
print("no default/old: ", resolve(v1, v2_no_default, old))
print("old reader/new: ", resolve(v2, v1, new))
print("alias rename:   ", resolve(v1, v2_renamed, old))
print("int -> long:    ", resolve(v1, v2_long, old))
print("long -> int:    ",
      resolve(v2_long, v1, {"id": 3, "status": "NEW"}))
