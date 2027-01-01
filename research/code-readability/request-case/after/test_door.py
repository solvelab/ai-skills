import unittest
from datetime import date

from door import admit_guest
from tickets import Ticket, TicketList

SHOW_DATE = date(2026, 5, 9)


class AdmitGuestTest(unittest.TestCase):
    def setUp(self):
        self.tickets = TicketList([Ticket("A17", "Ana", "row 4, seat 12", SHOW_DATE)])

    def test_welcomes_guest_on_show_date(self):
        self.assertEqual(
            admit_guest("A17", self.tickets, SHOW_DATE),
            "Welcome, Ana. Your seat is row 4, seat 12.",
        )

    def test_refuses_ticket_for_another_day(self):
        self.assertEqual(
            admit_guest("A17", self.tickets, date(2026, 5, 10)),
            "This ticket is not good for today.",
        )


if __name__ == "__main__":
    unittest.main()
