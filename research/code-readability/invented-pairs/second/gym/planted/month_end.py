import board
from members import Member

RANKING_SIZE = 10


def close_month(members: list[Member], month: str) -> None:
    by_visits = sorted(members, key=lambda member: member.visits(month), reverse=True)

    lines = [f"Visits in {month}"]
    for position, member in enumerate(by_visits[:RANKING_SIZE], start=1):
        lines.append(f"{position}. {member.name}: {member.visits(month)}")
    board.post("\n".join(lines))

    for member in members:
        member.has_discount = False
    for member in by_visits[:RANKING_SIZE]:
        member.has_discount = True
