from datetime import date

from tickets import TicketList


def admit_guest(code: str, tickets: TicketList, today: date) -> str:
    """Answer shown to the person who scans tickets at the entrance."""
    ticket = tickets.find(code)
    if ticket is None:
        return "No ticket has this code."
    if ticket.cancelled or ticket.show_date != today:
        return "This ticket is not good for today."
    return f"Welcome, {ticket.holder}. Your seat is {ticket.seat}."
