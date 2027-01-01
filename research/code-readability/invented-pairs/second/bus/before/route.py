from dataclasses import dataclass


@dataclass
class Route:
    line: str
    stops: list[str]
    minutes_between_stops: list[int]
    current: int = 0
