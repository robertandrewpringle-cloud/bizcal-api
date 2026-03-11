def test_week_number(client):
    r = client.get("/calendar/week-number?date=2024-03-11")
    assert r.status_code == 200
    assert r.json()["iso_week"] == 11

def test_quarter(client):
    r = client.get("/calendar/quarter?date=2024-02-15")
    assert r.json()["quarter"] == 1

def test_fiscal_year_default(client):
    r = client.get("/calendar/fiscal-year?date=2024-06-15")
    assert r.status_code == 200
    assert "fiscal_year" in r.json()

def test_fiscal_year_custom_start(client):
    r = client.get("/calendar/fiscal-year?date=2024-06-15&fiscal_start_month=4")
    assert r.json()["fiscal_year"] == 2025

def test_month_boundaries(client):
    r = client.get("/calendar/month-boundaries?year=2024&month=2")
    data = r.json()
    assert data["last_calendar_day"] == "2024-02-29"  # leap year

def test_nth_weekday(client):
    r = client.get("/calendar/nth-weekday?year=2026&month=3&n=1&weekday=0")
    assert r.json()["date"] == "2026-03-02"

def test_nth_weekday_invalid(client):
    r = client.get("/calendar/nth-weekday?year=2026&month=5&n=5&weekday=0")
    assert r.status_code == 400

def test_days_until(client):
    r = client.get("/calendar/days-until?date=2024-03-11")
    assert r.status_code == 200
    data = r.json()
    assert "end_of_week" in data
    assert "end_of_month" in data
    assert "end_of_quarter" in data
    assert "end_of_year" in data

def test_date_info(client):
    r = client.get("/calendar/date-info?date=2024-12-25&country=US")
    data = r.json()
    assert data["is_holiday"] is True
    assert "Christmas" in data["holiday_name"]
    assert data["is_business_day"] is False

def test_date_info_no_country(client):
    r = client.get("/calendar/date-info?date=2024-03-11")
    assert r.status_code == 200
