import functools

def count_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return func(*args, **kwargs)
    wrapper.calls = 0
    return wrapper

@count_calls
def normalize_status(s):
    """Upper-case and trim a status code."""
    return s.strip().upper()

print(normalize_status(" shipped "), normalize_status("new"))
print(normalize_status.calls, normalize_status.__name__)
print(normalize_status.__doc__)

def no_wraps(func):
    def wrapper(*args, **kwargs):
        func(*args, **kwargs)          # result not returned
    return wrapper

@no_wraps
def double(x):
    return 2 * x

print(double(21), double.__name__)
