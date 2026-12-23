import os, tempfile

os.environ.update(OWNER_PASSWORD="test-password", SECRET_KEY="k" * 40,
                  DATA_DIR=tempfile.mkdtemp())
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_full_flow():
    assert client.get("/products").status_code == 401
    assert client.post("/auth/login", json={"password": "bad"}).status_code == 401
    token = client.post("/auth/login", json={"password": "test-password"}).json()["token"]
    h = {"Authorization": f"Bearer {token}"}
    r = client.post("/products", json={"name": "ফেস ওয়াশ", "price": 450}, headers=h)
    assert r.status_code == 201
