def make_range_check(low, high):
    def check(value):
        return low <= value < high   # low, high captured
    return check

is_month_day = make_range_check(1, 32)
print(is_month_day(15), is_month_day(32))

checks = [lambda v: v > limit for limit in (10, 20, 30)]
print([c(25) for c in checks])            # all use limit=30

checks = [lambda v, limit=limit: v > limit
          for limit in (10, 20, 30)]
print([c(25) for c in checks])

def make_counter():
    count = 0
    def increment():
        nonlocal count
        count += 1
        return count
    return increment

counter = make_counter()
counter(); counter()
print(counter())
