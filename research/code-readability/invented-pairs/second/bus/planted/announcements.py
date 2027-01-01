from route import Route

ANNOUNCE_AT = 2


def should_announce(route: Route, stop: str) -> bool:
    return route.distance_to(stop) <= ANNOUNCE_AT
