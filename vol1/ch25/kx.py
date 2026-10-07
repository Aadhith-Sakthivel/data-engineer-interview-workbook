"""Shared setup for Chapter 25 (confluent-kafka 2.15.1)."""
from confluent_kafka.admin import AdminClient, NewTopic

B = "localhost:19092"                 # bootstrap servers

def new_topic(name, partitions=3, rf=3, config=None,
              assign=None):
    """Create a topic and wait until it exists."""
    admin = AdminClient({"bootstrap.servers": B})
    if assign:                         # explicit replica lists
        t = NewTopic(name, len(assign),
                     replica_assignment=assign,
                     config=config or {})
    else:
        t = NewTopic(name, partitions, rf, config=config or {})
    for f in admin.create_topics([t]).values():
        f.result()                     # raises on failure
    return name
