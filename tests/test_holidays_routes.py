def test_list_us_holidays(client):
    r = client.get("/holidays/list?country=US&year=2024")
    assert r.status_code == 200
    data = r.json()
    assert "holidays" in data
    assert len(data["holidays"]) > 0
    assert "date" in data["holidays"][0]
    assert "name" in data["holidays"][0]

def test_list_with_region(client):
    r = client.get("/holidays/list?country=GB&year=2024&region=SCT")
    assert r.status_code == 200

def test_is_holiday_true(client):
    r = client.get("/holidays/is-holiday?date=2024-12-25&country=US")
    assert r.json()["is_holiday"] is True

def test_is_holiday_false(client):
    r = client.get("/holidays/is-holiday?date=2024-03-15&country=US")
    assert r.json()["is_holiday"] is False

def test_next_holiday(client):
    r = client.get("/holidays/next?date=2024-12-24&country=US")
    assert r.status_code == 200
    data = r.json()
    assert data["next_holiday"]["date"] == "2024-12-25"

def test_countries(client):
    r = client.get("/holidays/countries")
    assert r.status_code == 200
    data = r.json()
    assert "countries" in data
    assert len(data["countries"]) == 15

def test_invalid_country_returns_400(client):
    r = client.get("/holidays/list?country=XX&year=2024")
    assert r.status_code == 400
