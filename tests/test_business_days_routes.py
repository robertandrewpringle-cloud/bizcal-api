def test_between(client):
    r = client.get("/business-days/between?start=2024-03-11&end=2024-03-18")
    assert r.status_code == 200
    assert r.json()["business_days"] == 5

def test_between_with_country(client):
    r = client.get("/business-days/between?start=2024-07-01&end=2024-07-08&country=US")
    assert r.json()["business_days"] == 4  # July 4 excluded

def test_add(client):
    r = client.get("/business-days/add?date=2024-03-15&days=1")
    assert r.json()["result_date"] == "2024-03-18"

def test_subtract(client):
    r = client.get("/business-days/subtract?date=2024-03-18&days=1")
    assert r.json()["result_date"] == "2024-03-15"

def test_next(client):
    r = client.get("/business-days/next?date=2024-03-15")
    assert r.json()["next_business_day"] == "2024-03-18"

def test_previous(client):
    r = client.get("/business-days/previous?date=2024-03-18")
    assert r.json()["previous_business_day"] == "2024-03-15"

def test_is_business_day_true(client):
    r = client.get("/business-days/is-business-day?date=2024-03-11")
    assert r.json()["is_business_day"] is True

def test_is_business_day_saturday(client):
    r = client.get("/business-days/is-business-day?date=2024-03-09")
    assert r.json()["is_business_day"] is False

def test_invalid_date_returns_422(client):
    r = client.get("/business-days/between?start=not-a-date&end=2024-03-18")
    assert r.status_code == 422

def test_invalid_country_returns_400(client):
    r = client.get("/business-days/between?start=2024-03-11&end=2024-03-18&country=XX")
    assert r.status_code == 400
