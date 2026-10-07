import pendulum
from airflow.timetables.base import TimeRestriction
from airflow.timetables.interval import (
    CronDataIntervalTimetable)
from airflow.timetables.trigger import CronTriggerTimetable

LON = "Europe/London"          # clocks go forward on 29 March
start = pendulum.datetime(2026, 3, 27, tz="UTC")

def runs(tt, n=3):
    limit = TimeRestriction(earliest=start, latest=None,
                            catchup=True)
    last = None
    for _ in range(n):
        info = tt.next_dagrun_info(
            last_automated_data_interval=last,
            restriction=limit)
        s, e = info.data_interval.start, info.data_interval.end
        at = info.run_after.in_tz("UTC")
        print(f"  runs {at:%m-%d %H:%M} UTC, "
              f"interval {(e - s).in_hours()}h")
        last = info.data_interval

print("cron trigger (a point in time):")
runs(CronTriggerTimetable("0 2 * * *", timezone=LON))
print("cron data interval (the previous day):")
runs(CronDataIntervalTimetable("0 2 * * *", timezone=LON))
