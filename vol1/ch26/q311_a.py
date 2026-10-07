import json
from avro.compatibility import (
    ReaderWriterCompatibilityChecker, SchemaCompatibilityType)
from avro.schema import parse

def order(*extra, id_type="int"):
    return parse(json.dumps({"type": "record", "name": "Order",
        "fields": [{"name": "id", "type": id_type},
                   {"name": "status", "type": "string"},
                   *extra]}))

def can_read(reader, writer):
    r = ReaderWriterCompatibilityChecker().get_compatibility(
        reader, writer)
    return r.compatibility is SchemaCompatibilityType.compatible

def check(old, new):          # against one previous version
    back, fwd = can_read(new, old), can_read(old, new)
    full = "FULL" if back and fwd else ""
    text = f"BACKWARD={back!s:5} FORWARD={fwd!s:5} {full}"
    return text.strip()

v1 = order()
changes = {
  "add optional": order({"name": "channel", "type": "string",
                         "default": "web"}),
  "add required": order({"name": "channel", "type": "string"}),
  "id int->long": order(id_type="long"),
  "drop status": parse(json.dumps({"type": "record", "name":
      "Order", "fields": [{"name": "id", "type": "int"}]})),
}
for name, v2 in changes.items():
    print(f"{name:13}", check(v1, v2))
