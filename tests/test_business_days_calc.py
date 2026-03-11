import pytest
from datetime import date
from api.calculators.business_days import (
    is_business_day, business_days_between,
    add_business_days, subtract_business_days,
    next_business_day, previous_business_day,
)


class TestIsBusinessDay:
    def test_weekday_is_business_day(self):
        assert is_business_day(date(2024, 3, 11)) is True  # Monday

    def test_saturday_is_not_business_day(self):
        assert is_business_day(date(2024, 3, 9)) is False

    def test_sunday_is_not_business_day(self):
        assert is_business_day(date(2024, 3, 10)) is False

    def test_holiday_is_not_business_day(self):
        assert is_business_day(date(2024, 12, 25), "US") is False

    def test_holiday_on_weekend_not_double_counted(self):
        # Christmas 2022 was on Sunday — Monday Dec 26 is observed
        assert is_business_day(date(2022, 12, 26), "US") is False  # observed holiday
        assert is_business_day(date(2022, 12, 27), "US") is True   # Tuesday is fine

    def test_weekday_with_no_country_ignores_holidays(self):
        assert is_business_day(date(2024, 12, 25)) is True  # Christmas but no country


class TestBusinessDaysBetween:
    def test_same_day_is_zero(self):
        d = date(2024, 3, 11)
        assert business_days_between(d, d) == 0

    def test_one_week_is_five(self):
        assert business_days_between(date(2024, 3, 11), date(2024, 3, 18)) == 5

    def test_excludes_weekend(self):
        # Mon to Mon = 5 business days (Mon-Fri)
        assert business_days_between(date(2024, 3, 4), date(2024, 3, 11)) == 5

    def test_excludes_holiday(self):
        # July 4 2024 is Thursday
        result = business_days_between(date(2024, 7, 1), date(2024, 7, 8), "US")
        # Mon=1, Tue=2, Wed=3, Thu=holiday, Fri=4 → 4 business days
        assert result == 4

    def test_reversed_dates_same_result(self):
        a = date(2024, 3, 11)
        b = date(2024, 3, 18)
        assert business_days_between(a, b) == business_days_between(b, a)

    def test_cross_year_boundary(self):
        # Dec 30 (Mon) to Jan 6 (Mon) = 5 business days (skipping New Year's)
        result = business_days_between(date(2024, 12, 30), date(2025, 1, 6), "US")
        assert result == 4  # Dec 30, 31, Jan 2, 3 (Jan 1 is New Year's)


class TestAddBusinessDays:
    def test_add_five_from_monday(self):
        assert add_business_days(date(2024, 3, 11), 5) == date(2024, 3, 18)

    def test_add_zero_returns_same(self):
        assert add_business_days(date(2024, 3, 11), 0) == date(2024, 3, 11)

    def test_add_crosses_weekend(self):
        assert add_business_days(date(2024, 3, 15), 1) == date(2024, 3, 18)  # Fri+1=Mon

    def test_add_skips_holiday(self):
        # July 3 2024 (Wed) + 1 = July 5 (Fri), skipping July 4 holiday
        assert add_business_days(date(2024, 7, 3), 1, "US") == date(2024, 7, 5)

    def test_add_crosses_year_boundary(self):
        assert add_business_days(date(2024, 12, 31), 1, "US") == date(2025, 1, 2)  # Skip NY


class TestSubtractBusinessDays:
    def test_subtract_five_from_monday(self):
        assert subtract_business_days(date(2024, 3, 18), 5) == date(2024, 3, 11)

    def test_subtract_crosses_weekend(self):
        assert subtract_business_days(date(2024, 3, 18), 1) == date(2024, 3, 15)  # Mon-1=Fri

    def test_subtract_skips_holiday(self):
        assert subtract_business_days(date(2024, 7, 5), 1, "US") == date(2024, 7, 3)  # skip Jul 4


class TestNextPreviousBusinessDay:
    def test_next_from_friday_is_monday(self):
        assert next_business_day(date(2024, 3, 15)) == date(2024, 3, 18)

    def test_next_skips_holiday(self):
        # Dec 24 (Tue) next = Dec 26 (Thu), skipping Christmas
        assert next_business_day(date(2024, 12, 24), "US") == date(2024, 12, 26)

    def test_previous_from_monday_is_friday(self):
        assert previous_business_day(date(2024, 3, 18)) == date(2024, 3, 15)

    def test_previous_skips_holiday(self):
        assert previous_business_day(date(2024, 12, 26), "US") == date(2024, 12, 24)
