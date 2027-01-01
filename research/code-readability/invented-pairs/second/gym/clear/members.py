from dataclasses import dataclass, field


@dataclass
class Member:
    name: str
    visits_by_month: dict[str, int] = field(default_factory=dict)
    has_discount: bool = False

    def visits(self, month: str) -> int:
        return self.visits_by_month.get(month, 0)
