class PipelineError(Exception):
    """Base for errors this pipeline raises on purpose."""

class RetryableError(PipelineError):
    """Transient: the same call may succeed later."""

class PermanentError(PipelineError):
    """Retrying will not help."""

class RecordError(PermanentError):
    def __init__(self, record_id, reason):
        super().__init__(f"record {record_id}: {reason}")
        self.record_id, self.reason = record_id, reason

def classify(exc):
    if isinstance(exc, RetryableError):
        return "retry"
    if isinstance(exc, PermanentError):
        return "fail"
    return "bug"                          # not ours: re-raise

errors = [RetryableError("timeout"), RecordError(7, "bad date"),
          KeyError("qty")]
for e in errors:
    print(type(e).__name__, classify(e), str(e))
err = errors[1]
print(err.record_id, err.reason)
