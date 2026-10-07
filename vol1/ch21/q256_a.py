# 20 sensors each wait for a file that lands after 60 minutes,
# checking every 5 minutes. A check takes about 1 second.
SENSORS, WAIT_MIN, EVERY_MIN, CHECK_SEC = 20, 60, 5, 1

checks = WAIT_MIN // EVERY_MIN + 1
slot_minutes = {
    # holds a worker slot for the whole wait
    "blocking poke": SENSORS * WAIT_MIN,
    # releases the slot between checks
    "reschedule": SENSORS * checks * CHECK_SEC / 60,
    # no worker slot while waiting (trigger process)
    "deferred": 0,
}
for mode, minutes in slot_minutes.items():
    print(f"{mode:13} worker-slot minutes: {minutes:6.1f}")
print("checks per sensor:", checks)
