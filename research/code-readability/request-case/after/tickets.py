from dataclasses import dataclass
from datetime import date


@dataclass
class Ticket:
    code: str
    holder: str
    seat: str
    show_date: date
    cancelled: bool = False
    used: bool = False


class TicketList:
    def __init__(self, tickets: list[Ticket]):
        self._by_code = {ticket.code: ticket for ticket in tickets}

    def find(self, code: str) -> Ticket | None:
        return self._by_code.get(code)


def is_ticket_valid(ticket: Ticket, today: date) -> bool:
    if ticket.cancelled or ticket.used or ticket.show_date != today:
        return False
    ticket.used = True
    return True
