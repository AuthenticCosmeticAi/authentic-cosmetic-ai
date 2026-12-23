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
    pid = r.json()["id"]
    assert len(client.get("/products", params={"q": "ফেস"}, headers=h).json()) == 1
    r = client.put(f"/products/{pid}", json={"name": "Face Wash", "price": 500}, headers=h)
    assert r.json()["price"] == 500
    bad = {"file": ("a.txt", b"hello")}
    assert client.post(f"/products/{pid}/image", files=bad, headers=h).status_code == 415
    png = {"file": ("a.png", b"\x89PNG\r\n\x1a\nxxxx")}
    name = client.post(f"/products/{pid}/image", files=png, headers=h).json()["image"]
    assert client.get(f"/uploads/{name}").status_code == 200
    assert client.delete(f"/products/{pid}", headers=h).status_code == 200
    assert client.get(f"/uploads/{name}").status_code == 404
