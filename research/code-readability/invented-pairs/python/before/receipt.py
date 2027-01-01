from loans import Loan, due_date


def receipt_text(loan: Loan) -> str:
    return f"{loan.title}\nBring it back by {due_date(loan):%d %B %Y}"
