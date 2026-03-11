import pytest
from datetime import date
from api.calculators.calendar import (
    week_number, quarter_info, fiscal_year_info,
    month_boundaries, nth_weekday, days_until, date_info,
)


class TestWeekNumber:
    def test_known_week(self):
        result = week_number(date(2024, 3, 11))
        assert result["iso_week"] == 11
        assert result["iso_year"] == 2024

    def test_week_1_jan(self):
        result = week_number(date(2025, 1, 1))
        assert result["iso_week"] == 1

    def test_year_boundary_week(self):
        # Dec 30 2024 is ISO week 1 of 2025
        result = week_number(date(2024, 12, 30))
        assert result["iso_year"] == 2025
        assert result["iso_week"] == 1


class TestQuarterInfo:
    def test_q1(self):
        result = quarter_info(date(2024, 2, 15))
        assert result["quarter"] == 1
        assert result["quarter_start"] == date(2024, 1, 1)
        assert result["quarter_end"] == date(2024, 3, 31)

    def test_q2(self):
        result = quarter_info(date(2024, 5, 1))
        assert result["quarter"] == 2

    def test_q3(self):
        result = quarter_info(date(2024, 8, 31))
        assert result["quarter"] == 3

    def test_q4(self):
        result = quarter_info(date(2024, 12, 31))
        assert result["quarter"] == 4

    def test_days_remaining_in_quarter(self):
        result = quarter_info(date(2024, 3, 31))
        assert result["days_remaining_in_quarter"] == 0


class TestFiscalYearInfo:
    def test_calendar_fiscal_year_jan(self):
        result = fiscal_year_info(date(2024, 6, 15), fiscal_start_month=1)
        assert result["fiscal_year"] == 2024

    def test_fiscal_year_april_start(self):
        # UK fiscal year starts April 1
        result = fiscal_year_info(date(2024, 6, 15), fiscal_start_month=4)
        assert result["fiscal_year"] == 2025  # FY2025 runs Apr 2024 - Mar 2025

    def test_fiscal_year_october_start(self):
        # US federal fiscal year starts Oct 1
        result = fiscal_year_info(date(2024, 11, 1), fiscal_start_month=10)
        assert result["fiscal_year"] == 2025

    def test_fiscal_year_has_required_fields(self):
        result = fiscal_year_info(date(2024, 3, 11))
        assert "fiscal_year" in result
        assert "fiscal_year_start" in result
        assert "fiscal_year_end" in result
        assert "days_elapsed" in result
        assert "days_remaining" in result


class TestMonthBoundaries:
    def test_january_boundaries(self):
        result = month_boundaries(2024, 1)
        assert result["first_calendar_day"] == date(2024, 1, 1)
        assert result["last_calendar_day"] == date(2024, 1, 31)

    def test_first_business_day_jan_2024(self):
        # Jan 1 2024 is Monday but it's a holiday; Jan 2 is first biz day
        result = month_boundaries(2024, 1, "US")
        assert result["first_business_day"] == date(2024, 1, 2)

    def test_last_business_day_dec_2024(self):
        # Dec 31 2024 is Tuesday
        result = month_boundaries(2024, 12, "US")
        assert result["last_business_day"] == date(2024, 12, 31)

    def test_february_leap_year(self):
        result = month_boundaries(2024, 2)
        assert result["last_calendar_day"] == date(2024, 2, 29)

    def test_february_non_leap_year(self):
        result = month_boundaries(2023, 2)
        assert result["last_calendar_day"] == date(2023, 2, 28)


class TestNthWeekday:
    def test_first_monday_march_2026(self):
        assert nth_weekday(2026, 3, 1, 0) == date(2026, 3, 2)  # n=1, weekday=Mon=0

    def test_third_monday_march_2026(self):
        assert nth_weekday(2026, 3, 3, 0) == date(2026, 3, 16)

    def test_last_friday(self):
        # Last Friday of March 2026
        assert nth_weekday(2026, 3, -1, 4) == date(2026, 3, 27)

    def test_fifth_monday_may_2026(self):
        # May 2026: Mondays are 4, 11, 18, 25 — no 5th Monday
        with pytest.raises(ValueError):
            nth_weekday(2026, 5, 5, 0)


class TestDaysUntil:
    def test_days_until_end_of_week(self):
        result = days_until(date(2024, 3, 11))  # Monday
        assert result["end_of_week"] == 6  # Mon to Sun = 6

    def test_days_until_end_of_month(self):
        result = days_until(date(2024, 3, 11))
        assert result["end_of_month"] == 20  # 31 - 11 = 20

    def test_days_until_end_of_year(self):
        result = days_until(date(2024, 12, 1))
        assert result["end_of_year"] == 30


class TestDateInfo:
    def test_returns_all_fields(self):
        result = date_info(date(2024, 3, 11), "US")
        assert "date" in result
        assert "day_of_week" in result
        assert "is_weekend" in result
        assert "is_business_day" in result
        assert "is_holiday" in result
        assert "holiday_name" in result
        assert "iso_week" in result
        assert "iso_year" in result
        assert "quarter" in result
        assert "fiscal_year" in result
        assert "days_until_end_of_month" in result
        assert "days_until_end_of_quarter" in result
        assert "days_until_end_of_year" in result

    def test_christmas_is_holiday(self):
        result = date_info(date(2024, 12, 25), "US")
        assert result["is_holiday"] is True
        assert result["is_business_day"] is False
        assert "Christmas" in result["holiday_name"]
