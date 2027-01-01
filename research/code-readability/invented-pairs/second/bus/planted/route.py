from dataclasses import dataclass


@dataclass
class Route:
    line: str
    stops: list[str]
    minutes_between_stops: list[int]
    current: int = 0

    def distance_to(self, stop: str) -> int:
        end = self.stops.index(stop, self.current)
        return sum(self.minutes_between_stops[self.current:end])
