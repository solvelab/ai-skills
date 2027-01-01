from dataclasses import dataclass
from datetime import date, timedelta

LOAN_DAYS = 21


@dataclass
class Loan:
    title: str
    reader: str
    borrowed_on: date


def due_date(loan: Loan) -> date:
    return loan.borrowed_on + timedelta(days=LOAN_DAYS)
