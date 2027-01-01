from route import Route


def screen_text(route: Route, stop: str) -> str:
    return f"Line {route.line}, going to {route.stops[-1]}"
