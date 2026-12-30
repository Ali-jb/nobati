"""House time (BASE-1, BASE-2). Every datetime in the app is Tehran time without a zone."""

from datetime import UTC, date, datetime, timedelta

TEHRAN = timedelta(hours=3, minutes=30)
DAY_STARTS = timedelta(hours=4)
DAYS = ("sat", "sun", "mon", "tue", "wed", "thu", "fri")


def real_now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None) + TEHRAN


def house_day(at: datetime) -> date:
    return (at - DAY_STARTS).date()


def day_begins(day: date) -> datetime:
    return datetime(day.year, day.month, day.day) + DAY_STARTS


def day_index(day: date) -> int:
    """0 for Saturday to 6 for Friday."""
    return (day.weekday() + 2) % 7


def week_start(day: date) -> date:
    return day - timedelta(days=day_index(day))


def written(at: datetime) -> str:
    return at.isoformat(timespec="minutes")
