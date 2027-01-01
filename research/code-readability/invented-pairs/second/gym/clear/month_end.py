import board
from members import Member

RANKING_SIZE = 10
DISCOUNTS_PER_MONTH = 10


def close_month(members: list[Member], month: str) -> None:
    by_visits = sorted(members, key=lambda member: member.visits(month), reverse=True)
    post_ranking(by_visits[:RANKING_SIZE], month)
    replace_discounts(members, by_visits[:DISCOUNTS_PER_MONTH])


def post_ranking(ranking: list[Member], month: str) -> None:
    lines = [f"Visits in {month}"]
    for position, member in enumerate(ranking, start=1):
        lines.append(f"{position}. {member.name}: {member.visits(month)}")
    board.post("\n".join(lines))


def replace_discounts(members: list[Member], winners: list[Member]) -> None:
    for member in members:
        member.has_discount = False
    for winner in winners:
        winner.has_discount = True
