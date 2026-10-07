import contextlib, io, os
import pendulum
from datetime import timedelta
from airflow.sdk import dag, task

attempts = []

@dag(schedule=None, catchup=False,
     start_date=pendulum.datetime(2026, 3, 1, tz="UTC"))
def retry_demo():
    @task(retries=3, retry_delay=timedelta(seconds=0),
          execution_timeout=timedelta(minutes=10))
    def extract():
        attempts.append(1)
        if len(attempts) < 3:           # transient failures
            raise TimeoutError("source timed out")
        return "orders/2026-03-01.parquet"   # a path, not data
    extract()

d = retry_demo()
if __name__ == "__main__":
    with contextlib.redirect_stdout(io.StringIO()), \
         contextlib.redirect_stderr(io.StringIO()):
        day = pendulum.datetime(2026, 3, 2, tz="UTC")
        run = d.test(logical_date=day)
    print("run state:", run.state, "| attempts:", len(attempts))
