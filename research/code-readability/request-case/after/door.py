from datetime import date

from tickets import TicketList, is_ticket_valid


def admit_guest(code: str, tickets: TicketList, today: date) -> str:
    """Answer shown to the person who scans tickets at the entrance."""
    ticket = tickets.find(code)
    if ticket is None:
        return "No ticket has this code."
    if not is_ticket_valid(ticket, today):
        return "This ticket is not good for today."
    return f"Welcome, {ticket.holder}. Your seat is {ticket.seat}."
