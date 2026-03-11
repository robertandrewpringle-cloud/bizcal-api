from datetime import date, timedelta
from typing import Optional
from api.calculators.holidays import get_holidays


def is_business_day(d: date, country: Optional[str] = None, region: Optional[str] = None) -> bool:
    if d.weekday() >= 5:
        return False
    if country:
        h = get_holidays(d.year, country, region)
        return d not in h
    return True


def business_days_between(
    start: date, end: date,
    country: Optional[str] = None, region: Optional[str] = None
) -> int:
    if start == end:
        return 0
    if start > end:
        start, end = end, start
    count = 0
    current = start
    # Cache holidays for each year in range
    holiday_cache: dict[int, set] = {}
    while current < end:
        year = current.year
        if year not in holiday_cache:
            holiday_cache[year] = set(get_holidays(year, country, region).keys()) if country else set()
        if current.weekday() < 5 and current not in holiday_cache[year]:
            count += 1
        current += timedelta(days=1)
    return count


def add_business_days(
    start: date, n: int,
    country: Optional[str] = None, region: Optional[str] = None
) -> date:
    if n == 0:
        return start
    if n < 0:
        return subtract_business_days(start, -n, country, region)
    current = start
    remaining = n
    holiday_cache: dict[int, set] = {}
    while remaining > 0:
        current += timedelta(days=1)
        year = current.year
        if year not in holiday_cache:
            holiday_cache[year] = set(get_holidays(year, country, region).keys()) if country else set()
        if current.weekday() < 5 and current not in holiday_cache[year]:
            remaining -= 1
    return current


def subtract_business_days(
    start: date, n: int,
    country: Optional[str] = None, region: Optional[str] = None
) -> date:
    if n == 0:
        return start
    if n < 0:
        return add_business_days(start, -n, country, region)
    current = start
    remaining = n
    holiday_cache: dict[int, set] = {}
    while remaining > 0:
        current -= timedelta(days=1)
        year = current.year
        if year not in holiday_cache:
            holiday_cache[year] = set(get_holidays(year, country, region).keys()) if country else set()
        if current.weekday() < 5 and current not in holiday_cache[year]:
            remaining -= 1
    return current


def next_business_day(
    d: date,
    country: Optional[str] = None, region: Optional[str] = None
) -> date:
    current = d + timedelta(days=1)
    holiday_cache: dict[int, set] = {}
    while True:
        year = current.year
        if year not in holiday_cache:
            holiday_cache[year] = set(get_holidays(year, country, region).keys()) if country else set()
        if current.weekday() < 5 and current not in holiday_cache[year]:
            return current
        current += timedelta(days=1)


def previous_business_day(
    d: date,
    country: Optional[str] = None, region: Optional[str] = None
) -> date:
    current = d - timedelta(days=1)
    holiday_cache: dict[int, set] = {}
    while True:
        year = current.year
        if year not in holiday_cache:
            holiday_cache[year] = set(get_holidays(year, country, region).keys()) if country else set()
        if current.weekday() < 5 and current not in holiday_cache[year]:
            return current
        current -= timedelta(days=1)
