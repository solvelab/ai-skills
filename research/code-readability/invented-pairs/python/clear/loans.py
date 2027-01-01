from dataclasses import dataclass
from datetime import date, timedelta

from opening_days import same_or_next_open_day

LOAN_DAYS = 21


@dataclass
class Loan:
    title: str
    reader: str
    borrowed_on: date


def due_date(loan: Loan) -> date:
    return same_or_next_open_day(loan.borrowed_on + timedelta(days=LOAN_DAYS))
