from tickets import TicketList


def describe_ticket(code: str, tickets: TicketList) -> str:
    """Answer given to a guest who asks about their ticket by phone."""
    ticket = tickets.find(code)
    if ticket is None:
        return "No ticket has this code."
    return f"{ticket.holder}, seat {ticket.seat}, {ticket.show_date:%d %B %Y}."


def cancel_ticket(code: str, tickets: TicketList) -> str:
    ticket = tickets.find(code)
    if ticket is None:
        return "No ticket has this code."
    ticket.cancelled = True
    return f"The ticket of {ticket.holder} is cancelled."
