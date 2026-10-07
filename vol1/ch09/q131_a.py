from collections import deque

valid_ids = {f"C{n}" for n in range(1, 100_001)}  # membership
print("C42" in valid_ids, "C0" in valid_ids)

tier = {"C1": "GOLD", "C2": "SILVER"}           # lookup
print(tier.get("C3", "NONE"))

recent = deque(maxlen=3)                        # last N
for event_id in range(1, 6):
    recent.append(event_id)
print(list(recent))

queue = deque(["job1", "job2"])                 # FIFO
queue.append("job3")
print(queue.popleft(), list(queue))
