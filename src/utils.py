import time


def relative_time(uts: int, fallback: str) -> str:
    SECONDS_IN_HOUR = 3600
    SECONDS_IN_DAY = 86400

    diff = int(time.time()) - uts

    if diff < SECONDS_IN_HOUR:
        minutes = round(diff / 60)
        return f"{minutes} min{'s' if minutes != 1 else ''} ago"
    if diff < SECONDS_IN_DAY:
        hours = round(diff / SECONDS_IN_HOUR)
        return f"{hours} hr{'s' if hours != 1 else ''} ago"
    return fallback
