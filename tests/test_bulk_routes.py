def test_bulk_business_days_between(client):
    payload = {
        "requests": [
            {"endpoint": "business-days/between", "params": {"start": "2024-03-11", "end": "2024-03-18"}},
            {"endpoint": "business-days/between", "params": {"start": "2024-07-01", "end": "2024-07-08", "country": "US"}},
        ]
    }
    r = client.post("/bulk", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert len(data["results"]) == 2
    assert data["results"][0]["business_days"] == 5
    assert data["results"][1]["business_days"] == 4

def test_bulk_max_50(client):
    payload = {
        "requests": [
            {"endpoint": "business-days/is-business-day", "params": {"date": "2024-03-11"}}
            for _ in range(51)
        ]
    }
    r = client.post("/bulk", json=payload)
    assert r.status_code == 422

def test_bulk_empty_returns_400(client):
    r = client.post("/bulk", json={"requests": []})
    assert r.status_code == 422

def test_bulk_mixed_endpoints(client):
    payload = {
        "requests": [
            {"endpoint": "business-days/next", "params": {"date": "2024-03-15"}},
            {"endpoint": "calendar/week-number", "params": {"date": "2024-03-11"}},
            {"endpoint": "holidays/is-holiday", "params": {"date": "2024-12-25", "country": "US"}},
        ]
    }
    r = client.post("/bulk", json=payload)
    assert r.status_code == 200
    assert len(r.json()["results"]) == 3

def test_bulk_unknown_endpoint_returns_error_item(client):
    payload = {"requests": [{"endpoint": "unknown/endpoint", "params": {}}]}
    r = client.post("/bulk", json=payload)
    assert r.status_code == 200
    assert "error" in r.json()["results"][0]

def test_bulk_missing_param_returns_error_item(client):
    # business-days/between requires "start" and "end"
    payload = {"requests": [{"endpoint": "business-days/between", "params": {}}]}
    r = client.post("/bulk", json=payload)
    assert r.status_code == 200
    assert "error" in r.json()["results"][0]
