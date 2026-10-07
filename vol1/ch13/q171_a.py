import json, logging, re, sys

SECRET = re.compile(r"(password|token|secret)=\S+", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")

class RedactFilter(logging.Filter):
    def filter(self, record):
        msg = record.getMessage()
        msg = SECRET.sub(lambda m: m.group(1) + "=***", msg)
        record.msg, record.args = EMAIL.sub("<email>", msg), ()
        return True

class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "level": record.levelname,
            "run": getattr(record, "run_id", None),
            "msg": record.getMessage()})

handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
handler.addFilter(RedactFilter())
base = logging.getLogger("etl")
base.addHandler(handler)
base.setLevel(logging.INFO)
base.propagate = False

log = logging.LoggerAdapter(base, {"run_id": "r-0410"})
log.info("login token=abc123 ok")
log.warning("bad row: %s", "asha.m@example.com")
