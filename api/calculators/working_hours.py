from datetime import datetime, timedelta, time, timezone
from typing import Optional
import zoneinfo
from api.calculators.holidays import get_holidays

WORK_START = time(9, 0)
WORK_END = time(17, 0)
WORK_SECONDS_PER_DAY = 8 * 3600


def _resolve_timezone(dt: datetime, tz_name: str) -> str:
    """Return the timezone name to use.

    If dt is already aware with a ZoneInfo, use its key.
    Otherwise fall back to tz_name.
    """
    if dt.tzinfo is not None and isinstance(dt.tzinfo, zoneinfo.ZoneInfo):
        return dt.tzinfo.key
    return tz_name


def _ensure_tz(dt: datetime, tz_name: str) -> datetime:
    tz = zoneinfo.ZoneInfo(tz_name)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=tz)
    return dt.astimezone(tz)


def _build_holiday_set(start_date, end_date, country, region) -> set:
    if not country:
        return set()
    holidays = set()
    for year in range(start_date.year, end_date.year + 2):
        holidays.update(get_holidays(year, country, region).keys())
    return holidays


def working_hours_between(
    start: datetime, end: datetime,
    timezone_name: str = "UTC",
    country: Optional[str] = None,
    region: Optional[str] = None,
) -> float:
    # Determine working timezone from the start datetime if it is already aware
    tz_name = _resolve_timezone(start, timezone_name)
    start = _ensure_tz(start, tz_name)
    end = _ensure_tz(end, tz_name)
    if start >= end:
        return 0.0

    tz = zoneinfo.ZoneInfo(tz_name)
    holiday_set = _build_holiday_set(start.date(), end.date(), country, region)
    total_seconds = 0.0
    current_date = start.date()
    end_date = end.date()

    while current_date <= end_date:
        if current_date.weekday() < 5 and current_date not in holiday_set:
            day_start = datetime.combine(current_date, WORK_START, tzinfo=tz)
            day_end = datetime.combine(current_date, WORK_END, tzinfo=tz)
            period_start = max(start, day_start)
            period_end = min(end, day_end)
            if period_end > period_start:
                total_seconds += (period_end - period_start).total_seconds()
        current_date += timedelta(days=1)

    return round(total_seconds / 3600, 4)


def add_working_hours(
    start: datetime, hours: float,
    timezone_name: str = "UTC",
    country: Optional[str] = None,
    region: Optional[str] = None,
) -> datetime:
    # Determine working timezone from the start datetime if it is already aware
    tz_name = _resolve_timezone(start, timezone_name)
    start = _ensure_tz(start, tz_name)
    tz = zoneinfo.ZoneInfo(tz_name)
    remaining_seconds = hours * 3600
    current = start
    holiday_cache: dict[int, set] = {}

    while remaining_seconds > 0:
        current_date = current.date()
        year = current_date.year
        if year not in holiday_cache:
            holiday_cache[year] = set(get_holidays(year, country, region).keys()) if country else set()

        if current.weekday() < 5 and current_date not in holiday_cache[year]:
            day_end = datetime.combine(current_date, WORK_END, tzinfo=tz)
            work_start = max(current, datetime.combine(current_date, WORK_START, tzinfo=tz))
            available = max(0.0, (day_end - work_start).total_seconds())
            if available >= remaining_seconds:
                return work_start + timedelta(seconds=remaining_seconds)
            remaining_seconds -= available

        # Advance to next work day start
        next_date = current_date + timedelta(days=1)
        current = datetime.combine(next_date, WORK_START, tzinfo=tz)

    return current


def calculate_deadline(
    start: datetime, sla_hours: float,
    timezone_name: str = "UTC",
    country: Optional[str] = None,
    region: Optional[str] = None,
) -> dict:
    # Determine working timezone from the start datetime if it is already aware
    tz_name = _resolve_timezone(start, timezone_name)
    deadline = add_working_hours(start, sla_hours, tz_name, country, region)
    calendar_days = (deadline.date() - start.date()).days
    # Count business days elapsed
    from api.calculators.business_days import business_days_between
    business_days = business_days_between(start.date(), deadline.date(), country, region)
    return {
        "deadline": deadline,
        "business_days_elapsed": business_days,
        "calendar_days_elapsed": calendar_days,
    }
