RETRYABLE_STATUS = {408, 429, 500, 502, 503, 504}

def classify_http(status):
    if 200 <= status < 300:
        return "ok"
    if status in RETRYABLE_STATUS:
        return "retry"
    return "fail"

def classify_exc(exc):
    if isinstance(exc, (TimeoutError, ConnectionError)):
        return "retry"
    if isinstance(exc, (ValueError, PermissionError)):
        return "fail"
    return "fail"          # unknown: don't retry blindly

for s in (200, 400, 401, 404, 409, 429, 503):
    print(s, classify_http(s))
for e in (TimeoutError(), ConnectionResetError(),
          PermissionError(), ValueError()):
    print(type(e).__name__, classify_exc(e))
