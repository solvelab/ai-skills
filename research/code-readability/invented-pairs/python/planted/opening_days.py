from datetime import date, timedelta


def same_or_next_open_day(day: date) -> date:
    return day + timedelta(days=max(0, 2 - day.isoweekday() % 7))
