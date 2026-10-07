import logging, sys

def get_logger(name):
    logger = logging.getLogger(name)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(
        "%(levelname)s %(name)s: %(message)s"))
    logger.addHandler(handler)           # added on EVERY call
    logger.setLevel(logging.INFO)
    return logger

get_logger("etl.load").info("first")
get_logger("etl.load").info("second")    # printed twice

logging.getLogger("etl.load").handlers.clear()

def setup_logging():
    root = logging.getLogger()
    if not root.handlers:                # configure once
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(
            "%(levelname)s %(name)s: %(message)s"))
        root.addHandler(handler)
    root.setLevel(logging.INFO)

setup_logging(); setup_logging()
log = logging.getLogger("etl.load")      # no own handler
log.debug("hidden: below INFO")
log.info("loaded %d rows into %s", 1200, "dw_orders")
try:
    1 / 0
except ZeroDivisionError:
    log.error("ratio failed: division by zero")
print(len(logging.getLogger().handlers))
