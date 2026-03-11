def test_between(client):
    r = client.get("/working-hours/between?start=2024-03-11T09:00:00&end=2024-03-11T17:00:00&timezone=America/New_York")
    assert r.status_code == 200
    assert r.json()["working_hours"] == 8.0

def test_between_default_utc(client):
    r = client.get("/working-hours/between?start=2024-03-11T09:00:00&end=2024-03-11T13:00:00")
    assert r.json()["working_hours"] == 4.0

def test_add_hours(client):
    r = client.get("/working-hours/add?start=2024-03-15T16:00:00&hours=2&timezone=America/New_York")
    assert r.status_code == 200
    data = r.json()
    assert "result_datetime" in data
    assert "country" in data
    assert "region" in data

def test_deadline(client):
    r = client.get("/working-hours/deadline?start=2024-03-11T09:00:00&sla_hours=8&timezone=America/New_York")
    assert r.status_code == 200
    data = r.json()
    assert "deadline" in data
    assert "business_days_elapsed" in data
    assert "calendar_days_elapsed" in data

def test_invalid_timezone_returns_400(client):
    r = client.get("/working-hours/between?start=2024-03-11T09:00:00&end=2024-03-11T17:00:00&timezone=Invalid/Zone")
    assert r.status_code == 400

def test_sla_hours_must_be_positive(client):
    r = client.get("/working-hours/deadline?start=2024-03-11T09:00:00&sla_hours=-1")
    assert r.status_code == 422
