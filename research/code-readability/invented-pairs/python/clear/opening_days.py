from datetime import date, timedelta

MONDAY, SUNDAY = 0, 6
CLOSED_DAYS = {SUNDAY, MONDAY}


def same_or_next_open_day(day: date) -> date:
    while day.weekday() in CLOSED_DAYS:
        day += timedelta(days=1)
    return day
