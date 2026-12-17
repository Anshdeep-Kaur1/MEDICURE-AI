from datetime import datetime, timedelta, timezone

from .config import settings

try:
    from zoneinfo import ZoneInfo
    _TZ = ZoneInfo(settings.TIMEZONE)
except Exception:  # tzdata missing -> fall back to IST fixed offset
    _TZ = timezone(timedelta(hours=5, minutes=30))


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def now_local() -> datetime:
    return datetime.now(_TZ)


def to_minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def display_time(hhmm: str | None) -> str | None:
    if not hhmm:
        return None
    h, m = hhmm.split(":")
    h = int(h)
    suffix = "AM" if h < 12 else "PM"
    return f"{(h % 12) or 12:02d}:{m} {suffix}"
