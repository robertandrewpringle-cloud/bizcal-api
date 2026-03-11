import pytest
from datetime import datetime, timezone
import zoneinfo
from api.calculators.working_hours import working_hours_between, add_working_hours, calculate_deadline

EST = zoneinfo.ZoneInfo("America/New_York")
UTC = timezone.utc


class TestWorkingHoursBetween:
    def test_same_datetime_is_zero(self):
        dt = datetime(2024, 3, 11, 10, 0, tzinfo=EST)
        assert working_hours_between(dt, dt) == 0.0

    def test_full_day_is_eight_hours(self):
        start = datetime(2024, 3, 11, 9, 0, tzinfo=EST)
        end = datetime(2024, 3, 11, 17, 0, tzinfo=EST)
        assert working_hours_between(start, end) == 8.0

    def test_half_day_is_four_hours(self):
        start = datetime(2024, 3, 11, 9, 0, tzinfo=EST)
        end = datetime(2024, 3, 11, 13, 0, tzinfo=EST)
        assert working_hours_between(start, end) == 4.0

    def test_weekend_hours_excluded(self):
        # Friday 9am to Monday 9am = 8 working hours (Friday only)
        start = datetime(2024, 3, 15, 9, 0, tzinfo=EST)  # Friday
        end = datetime(2024, 3, 18, 9, 0, tzinfo=EST)    # Monday
        assert working_hours_between(start, end) == 8.0

    def test_holiday_hours_excluded(self):
        # Christmas day 2024 (Wed) — 0 working hours
        start = datetime(2024, 12, 25, 9, 0, tzinfo=EST)
        end = datetime(2024, 12, 25, 17, 0, tzinfo=EST)
        assert working_hours_between(start, end, "America/New_York", "US") == 0.0

    def test_before_work_hours_ignored(self):
        start = datetime(2024, 3, 11, 7, 0, tzinfo=EST)  # 7am
        end = datetime(2024, 3, 11, 10, 0, tzinfo=EST)   # 10am
        assert working_hours_between(start, end) == 1.0  # Only 9-10am counts

    def test_after_work_hours_ignored(self):
        start = datetime(2024, 3, 11, 16, 0, tzinfo=EST)
        end = datetime(2024, 3, 11, 19, 0, tzinfo=EST)
        assert working_hours_between(start, end) == 1.0  # Only 16-17 counts

    def test_two_full_days(self):
        start = datetime(2024, 3, 11, 9, 0, tzinfo=EST)  # Monday
        end = datetime(2024, 3, 12, 17, 0, tzinfo=EST)   # Tuesday
        assert working_hours_between(start, end) == 16.0

    def test_naive_datetime_treated_as_utc(self):
        start = datetime(2024, 3, 11, 9, 0)
        end = datetime(2024, 3, 11, 17, 0)
        result = working_hours_between(start, end, "UTC")
        assert result == 8.0


class TestAddWorkingHours:
    def test_add_eight_hours_same_day(self):
        start = datetime(2024, 3, 11, 9, 0, tzinfo=EST)
        result = add_working_hours(start, 8)
        assert result.hour == 17
        assert result.date() == start.date()

    def test_add_crosses_end_of_day(self):
        start = datetime(2024, 3, 11, 15, 0, tzinfo=EST)  # 3pm
        result = add_working_hours(start, 4)  # 4 hours: 3-5pm + 2hrs next day
        assert result == datetime(2024, 3, 12, 11, 0, tzinfo=EST)

    def test_add_crosses_weekend(self):
        start = datetime(2024, 3, 15, 16, 0, tzinfo=EST)  # Friday 4pm
        result = add_working_hours(start, 2)  # 1hr Friday + 1hr Monday
        assert result == datetime(2024, 3, 18, 10, 0, tzinfo=EST)

    def test_add_skips_holiday(self):
        # Jul 3 2024 4pm + 2 working hours = Jul 5 10am (skip Jul 4)
        start = datetime(2024, 7, 3, 16, 0, tzinfo=EST)
        result = add_working_hours(start, 2, "America/New_York", "US")
        assert result == datetime(2024, 7, 5, 10, 0, tzinfo=EST)


class TestCalculateDeadline:
    def test_sla_8h_same_day(self):
        start = datetime(2024, 3, 11, 9, 0, tzinfo=EST)
        result = calculate_deadline(start, 8)
        assert result["deadline"] == datetime(2024, 3, 11, 17, 0, tzinfo=EST)

    def test_sla_crosses_day(self):
        start = datetime(2024, 3, 11, 15, 0, tzinfo=EST)
        result = calculate_deadline(start, 8)
        assert result["deadline"] == datetime(2024, 3, 12, 15, 0, tzinfo=EST)

    def test_sla_result_has_required_fields(self):
        start = datetime(2024, 3, 11, 9, 0, tzinfo=EST)
        result = calculate_deadline(start, 24)
        assert "deadline" in result
        assert "business_days_elapsed" in result
        assert "calendar_days_elapsed" in result
