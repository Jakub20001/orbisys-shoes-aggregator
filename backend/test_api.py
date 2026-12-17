from fastapi.testclient import TestClient
from api import app

client = TestClient(app)

def test_health_check():
    """Test 1: Czy serwer API odpowiada poprawnie statusem 200"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "online"

def test_get_offers_filtering():
    """Test 2: Czy filtrowanie po wkładce i cenie zwraca poprawne wyniki"""
    response = client.get("/offers?min_insole=28.0&max_price=500")
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    for shoe in data["results"]:
        assert shoe["insole_cm"] >= 28.0
        assert shoe["price_pln"] <= 500.0

def test_reject_zero_price_offer():
    """Test 3: Czy API odrzuca błędne oferty z ceną 0 zł"""
    bad_offer = { # type: ignore
        "brand": "TestBrand",
        "model": "ZeroPriceModel",
        "eu_size": 43,
        "insole_cm": 28.5,
        "width_type": "Standard",
        "price_pln": 0.0,
        "affiliate_url": "https://test-zero-price.pl",
        "image_url": ""
    }
    response = client.post("/offers", json=bad_offer) # type: ignore
    assert response.status_code == 200
    assert "Odrzucono" in response.json()["message"]

def test_create_price_alert():
    """Test 4: Czy zapisywanie alertu cenowego działa poprawnie"""
    alert_payload = { # type: ignore
        "user_email": "tester.qa@orbisys.pl",
        "target_insole_cm": 29.0,
        "max_price_pln": 399.0
    }
    response = client.post("/alerts", json=alert_payload) # type: ignore
    assert response.status_code == 200
    assert "tester.qa@orbisys.pl" in response.json()["message"]
