import pendulum
from airflow.sdk import Asset, dag, task

orders = Asset("s3://lake/clean/orders")    # a URI, not a file

@dag(schedule="0 2 * * *", catchup=False,
     start_date=pendulum.datetime(2026, 3, 1, tz="UTC"))
def clean_orders():
    @task(outlets=[orders])       # marks the asset updated
    def write():
        ...
    write()

@dag(schedule=[orders], catchup=False,  # runs after an update
     start_date=pendulum.datetime(2026, 3, 1, tz="UTC"))
def orders_mart():
    @task
    def build():
        ...
    build()

producer, consumer = clean_orders(), orders_mart()
print("producer:", type(producer.timetable).__name__)
print("consumer:", type(consumer.timetable).__name__)
outlets = producer.get_task("write").outlets
print("outlets:", [a.uri for a in outlets])
