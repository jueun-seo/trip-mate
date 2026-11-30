from fastapi.testclient import TestClient
from main import app

def test_my_app():
    res = TestClient(app).get('/api/about')
    assert res.status_code ==200 