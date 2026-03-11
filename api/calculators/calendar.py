from datetime import date, timedelta
from typing import Optional
import calendar
from api.calculators.holidays import get_holidays, is_holiday as _is_holiday
from api.calculators.business_days import is_business_day, next_business_day, previous_business_day

WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
QUARTER_MONTHS = {1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 2, 7: 3, 8: 3, 9: 3, 10: 4, 11: 4, 12: 4}
QUARTER_START_MONTH = {1: 1, 2: 4, 3: 7, 4: 10}
QUARTER_END_MONTH = {1: 3, 2: 6, 3: 9, 4: 12}


def week_number(d: date) -> dict:
    iso = d.isocalendar()
    return {
        "iso_week": iso.week,
        "iso_year": iso.year,
        "week_start": d - timedelta(days=d.weekday()),
        "week_end": d + timedelta(days=6 - d.weekday()),
    }


def quarter_info(d: date) -> dict:
    q = QUARTER_MONTHS[d.month]
    q_start_month = QUARTER_START_MONTH[q]
    q_end_month = QUARTER_END_MONTH[q]
    q_start = date(d.year, q_start_month, 1)
    last_day = calendar.monthrange(d.year, q_end_month)[1]
    q_end = date(d.year, q_end_month, last_day)
    return {
        "quarter": q,
        "quarter_start": q_start,
        "quarter_end": q_end,
        "days_elapsed_in_quarter": (d - q_start).days,
        "days_remaining_in_quarter": (q_end - d).days,
        "total_days_in_quarter": (q_end - q_start).days + 1,
    }


def fiscal_year_info(d: date, fiscal_start_month: int = 1) -> dict:
    if d.month >= fiscal_start_month:
        fy_start_year = d.year
    else:
        fy_start_year = d.year - 1

    fy_start = date(fy_start_year, fiscal_start_month, 1)
    # Fiscal year end is last day of month before fiscal_start_month next year
    fy_end_year = fy_start_year + 1
    fy_end_month = fiscal_start_month - 1 if fiscal_start_month > 1 else 12
    if fiscal_start_month == 1:
        fy_end_year = fy_start_year
        fy_end_month = 12
    last_day = calendar.monthrange(fy_end_year, fy_end_month)[1]
    fy_end = date(fy_end_year, fy_end_month, last_day)

    fiscal_year = fy_start_year + 1 if fiscal_start_month > 1 else fy_start_year

    return {
        "fiscal_year": fiscal_year,
        "fiscal_start_month": fiscal_start_month,
        "fiscal_year_start": fy_start,
        "fiscal_year_end": fy_end,
        "days_elapsed": (d - fy_start).days,
        "days_remaining": (fy_end - d).days,
        "total_days": (fy_end - fy_start).days + 1,
    }


def month_boundaries(
    year: int, month: int,
    country: Optional[str] = None, region: Optional[str] = None
) -> dict:
    first_day = date(year, month, 1)
    last_day_num = calendar.monthrange(year, month)[1]
    last_day = date(year, month, last_day_num)

    result = {
        "year": year,
        "month": month,
        "first_calendar_day": first_day,
        "last_calendar_day": last_day,
        "total_calendar_days": last_day_num,
    }

    if country:
        first_biz = first_day if is_business_day(first_day, country, region) else next_business_day(first_day, country, region)
        last_biz = last_day if is_business_day(last_day, country, region) else previous_business_day(last_day, country, region)
        result["first_business_day"] = first_biz
        result["last_business_day"] = last_biz

    return result


def nth_weekday(year: int, month: int, n: int, weekday: int) -> date:
    """
    Return the nth occurrence of weekday (0=Mon..6=Sun) in a given month.
    n=-1 means last occurrence.
    Raises ValueError if n exceeds occurrences in the month.
    """
    if n == -1:
        last_day = calendar.monthrange(year, month)[1]
        d = date(year, month, last_day)
        while d.weekday() != weekday:
            d -= timedelta(days=1)
        return d

    if n < 1:
        raise ValueError("n must be >= 1 or -1 for last")

    # Find first occurrence
    first = date(year, month, 1)
    days_ahead = weekday - first.weekday()
    if days_ahead < 0:
        days_ahead += 7
    first_occurrence = first + timedelta(days=days_ahead)
    result = first_occurrence + timedelta(weeks=n - 1)
    if result.month != month:
        raise ValueError(f"No {n}th weekday {weekday} in {year}-{month:02d}")
    return result


def days_until(d: date) -> dict:
    # End of week (Sunday)
    end_of_week = d + timedelta(days=6 - d.weekday())
    # End of month
    last_day_num = calendar.monthrange(d.year, d.month)[1]
    end_of_month = date(d.year, d.month, last_day_num)
    # End of quarter
    q_info = quarter_info(d)
    end_of_quarter = q_info["quarter_end"]
    # End of year
    end_of_year = date(d.year, 12, 31)
    return {
        "end_of_week": (end_of_week - d).days,
        "end_of_month": (end_of_month - d).days,
        "end_of_quarter": (end_of_quarter - d).days,
        "end_of_year": (end_of_year - d).days,
    }


def date_info(
    d: date,
    country: Optional[str] = None,
    region: Optional[str] = None,
    fiscal_start_month: int = 1,
) -> dict:
    h = get_holidays(d.year, country, region) if country else {}
    holiday = h.get(d)
    q = quarter_info(d)
    fy = fiscal_year_info(d, fiscal_start_month)
    w = week_number(d)
    du = days_until(d)
    return {
        "date": d.isoformat(),
        "day_of_week": WEEKDAY_NAMES[d.weekday()],
        "day_of_week_number": d.weekday(),
        "day_of_month": d.day,
        "day_of_year": d.timetuple().tm_yday,
        "is_weekend": d.weekday() >= 5,
        "is_business_day": is_business_day(d, country, region),
        "is_holiday": holiday is not None,
        "holiday_name": holiday or None,
        "iso_week": w["iso_week"],
        "iso_year": w["iso_year"],
        "week_start": w["week_start"].isoformat(),
        "week_end": w["week_end"].isoformat(),
        "quarter": q["quarter"],
        "quarter_start": q["quarter_start"].isoformat(),
        "quarter_end": q["quarter_end"].isoformat(),
        "days_elapsed_in_quarter": q["days_elapsed_in_quarter"],
        "days_remaining_in_quarter": q["days_remaining_in_quarter"],
        "fiscal_year": fy["fiscal_year"],
        "fiscal_year_start": fy["fiscal_year_start"].isoformat(),
        "fiscal_year_end": fy["fiscal_year_end"].isoformat(),
        "days_until_end_of_week": du["end_of_week"],
        "days_until_end_of_month": du["end_of_month"],
        "days_until_end_of_quarter": du["end_of_quarter"],
        "days_until_end_of_year": du["end_of_year"],
        "country": country,
        "region": region,
    }
