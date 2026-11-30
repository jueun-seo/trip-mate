import pytest
from fastapi.testclient import TestClient
from main import app


# /api/about은 아직 spec이 없어 구현하지 않았다. spec/about.md를 쓰면 skip을 지운다.
@pytest.mark.skip(reason='/api/about spec 없음 — 미구현')
def test_my_app():
    res = TestClient(app).get('/api/about')
    assert res.status_code == 200
