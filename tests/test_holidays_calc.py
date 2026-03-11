import pytest
from datetime import date
from api.calculators.holidays import get_holidays, is_holiday, list_holidays, next_holiday, supported_countries

class TestGetHolidays:
    def test_us_federal_christmas(self):
        h = get_holidays(2024, "US")
        assert date(2024, 12, 25) in h

    def test_us_state_texas_independence(self):
        h = get_holidays(2024, "US", "TX")
        assert date(2024, 3, 2) in h

    def test_uk_england_boxing_day(self):
        h = get_holidays(2024, "GB")
        assert date(2024, 12, 26) in h

    def test_germany_land_bavarian_holiday(self):
        # Allerheiligen (All Saints' Day) is specific to Bavaria (BY) in v0.65
        h = get_holidays(2024, "DE", "BY")
        assert date(2024, 11, 1) in h

    def test_invalid_country_returns_empty(self):
        h = get_holidays(2024, "XX")
        assert h == {}

    def test_invalid_region_returns_national_only(self):
        # Falls back to national holidays if region is invalid
        h = get_holidays(2024, "US", "INVALID")
        assert date(2024, 7, 4) in h  # Independence Day is national


class TestIsHoliday:
    def test_christmas_is_holiday(self):
        assert is_holiday(date(2024, 12, 25), "US") is True

    def test_regular_day_is_not_holiday(self):
        assert is_holiday(date(2024, 3, 15), "US") is False

    def test_weekend_is_not_holiday(self):
        # Weekends are not public holidays
        assert is_holiday(date(2024, 1, 6), "US") is False  # Saturday

    def test_observed_holiday(self):
        # July 4 2026 falls on Saturday; observed Friday July 3
        assert is_holiday(date(2026, 7, 3), "US") is True


class TestListHolidays:
    def test_returns_list_of_dicts(self):
        result = list_holidays(2024, "US")
        assert isinstance(result, list)
        assert len(result) > 0
        assert "date" in result[0]
        assert "name" in result[0]

    def test_sorted_by_date(self):
        result = list_holidays(2024, "US")
        dates = [r["date"] for r in result]
        assert dates == sorted(dates)

    def test_uk_scotland_has_st_andrews(self):
        result = list_holidays(2024, "GB", "SCT")
        names = [r["name"] for r in result]
        assert any("Andrew" in n for n in names)


class TestNextHoliday:
    def test_next_holiday_after_christmas(self):
        result = next_holiday(date(2024, 12, 26), "US")
        assert result["date"] > date(2024, 12, 26)

    def test_day_before_christmas_returns_christmas(self):
        result = next_holiday(date(2024, 12, 24), "US")
        assert result["date"] == date(2024, 12, 25)

    def test_on_holiday_returns_next_one(self):
        # On Christmas, next holiday is NOT Christmas itself
        result = next_holiday(date(2024, 12, 25), "US")
        assert result["date"] > date(2024, 12, 25)

    def test_unsupported_country_returns_none(self):
        result = next_holiday(date(2024, 6, 1), "XX")
        assert result is None


class TestSupportedCountries:
    def test_returns_dict(self):
        result = supported_countries()
        assert isinstance(result, dict)

    def test_us_has_states(self):
        result = supported_countries()
        assert "US" in result
        assert "TX" in result["US"]["regions"]
        assert "CA" in result["US"]["regions"]

    def test_gb_has_subdivisions(self):
        result = supported_countries()
        assert "GB" in result
        assert "ENG" in result["GB"]["regions"]
        assert "SCT" in result["GB"]["regions"]

    def test_fifteen_countries(self):
        result = supported_countries()
        assert len(result) == 15
