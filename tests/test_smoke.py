from fastapi.testclient import TestClient
import main

client = TestClient(main.app)

def test_root():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_polypharmacy_endpoint():
    payload = {"drugs": ["Aspirin", "Ibuprofen"], "age": 30}
    r = client.post("/polypharmacy/", json=payload)
    assert r.status_code == 200
