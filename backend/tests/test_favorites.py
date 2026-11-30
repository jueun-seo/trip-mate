# 찜 — spec/favorites.md 3 · 4 · 6절(주소와 응답 · 막을 것 · 완료 기준) 기준
# 찜은 사용자가 이미 눌러 둔 값과 겹칠 수 있다. 그래서 테스트가 만지는 장소는 시작 전에 찜 상태를 기억해 두었다가
# 끝날 때 원래대로 되돌린다. (일정처럼 "만든 것을 지운다"가 아니라 "바꾼 것을 되돌린다")
# (가정)이 붙은 스펙 항목은 주석에 표시했다.

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from database import SessionLocal
from main import app

client = TestClient(app)

URL = '/api/favorites'

# 시드한 장소
PLACE_A = '2744431'   # 오글오글오토캠핑장
PLACE_B = '125405'    # 토함산자연휴양림
PLACE_C = '1257271'   # 경주예술의전당
TOUCHED = [PLACE_A, PLACE_B, PLACE_C]

PLACE_NOT_FOUND = '장소를 찾을 수 없습니다.'
BODY_KEYS = {'contentid', 'favorited'}


# ── 되돌리기 · 도우미 ───────────────────────────────────

@pytest.fixture(autouse=True)
def restore_favorites():
    """테스트 전에 찜 상태를 기억하고, 끝나면 원래대로 되돌린다."""
    before = {}
    for contentid in TOUCHED:
        res = client.get(f'{URL}/{contentid}')
        if res.status_code == 200 and 'favorited' in res.json():
            before[contentid] = res.json()['favorited']
    yield
    for contentid, was_favorited in before.items():
        (client.put if was_favorited else client.delete)(f'{URL}/{contentid}')


def get(contentid):
    return client.get(f'{URL}/{contentid}')


def put(contentid):
    return client.put(f'{URL}/{contentid}')


def delete(contentid):
    return client.delete(f'{URL}/{contentid}')


def favorited(contentid):
    res = get(contentid)
    assert res.status_code == 200, res.text
    return res.json()['favorited']


def row_count(contentid):
    with SessionLocal() as db:
        return db.execute(
            text('select count(*) from favorites where contentid = :c'), {'c': contentid}
        ).scalar_one()


# ── 찜 상태 읽기 ────────────────────────────────────────

def test_찜하지_않은_장소는_GET이_favorited_false():
    delete(PLACE_A)
    res = get(PLACE_A)
    assert res.status_code == 200
    assert res.json() == {'contentid': PLACE_A, 'favorited': False}


def test_응답_본문의_키는_contentid와_favorited_두_개뿐():
    delete(PLACE_A)
    for res in (get(PLACE_A), put(PLACE_A), get(PLACE_A), delete(PLACE_A)):
        assert res.status_code == 200
        assert set(res.json()) == BODY_KEYS


# ── 찜하기 (PUT) ────────────────────────────────────────

def test_PUT은_200과_favorited_true():
    delete(PLACE_A)
    res = put(PLACE_A)
    assert res.status_code == 200
    assert res.json() == {'contentid': PLACE_A, 'favorited': True}


def test_PUT_뒤에_GET이_favorited_true():
    delete(PLACE_A)
    put(PLACE_A)
    assert favorited(PLACE_A) is True


def test_이미_찜한_장소에_PUT을_또_해도_200이고_true():
    delete(PLACE_A)
    assert put(PLACE_A).status_code == 200
    res = put(PLACE_A)
    assert res.status_code == 200
    assert res.json() == {'contentid': PLACE_A, 'favorited': True}


def test_PUT을_여러_번_해도_찜_행은_하나뿐():
    delete(PLACE_A)
    for _ in range(3):
        put(PLACE_A)
    assert row_count(PLACE_A) == 1


# ── 찜 취소 (DELETE) ────────────────────────────────────

def test_DELETE는_200과_favorited_false():
    put(PLACE_A)
    res = delete(PLACE_A)
    assert res.status_code == 200
    assert res.json() == {'contentid': PLACE_A, 'favorited': False}


def test_DELETE_뒤에_GET이_favorited_false():
    put(PLACE_A)
    delete(PLACE_A)
    assert favorited(PLACE_A) is False
    assert row_count(PLACE_A) == 0


def test_찜하지_않은_장소에_DELETE를_해도_200이고_false():  # (가정)
    delete(PLACE_A)
    res = delete(PLACE_A)
    assert res.status_code == 200
    assert res.json() == {'contentid': PLACE_A, 'favorited': False}


# ── 누른 대로 목표 상태로 맞춘다 ────────────────────────

def test_요청한_상태가_앞선_상태와_상관없이_그대로_결과가_된다():
    # 다른 탭에서 상태가 바뀌어 화면이 옛 상태여도, 누른 요청의 목표 상태가 결과다.
    delete(PLACE_A)
    assert put(PLACE_A).json()['favorited'] is True      # 빈 하트를 눌러 찜
    assert put(PLACE_A).json()['favorited'] is True      # 옛 빈 하트를 또 눌러도 찜
    assert delete(PLACE_A).json()['favorited'] is False  # 채워진 하트를 눌러 취소
    assert delete(PLACE_A).json()['favorited'] is False  # 옛 채워진 하트를 또 눌러도 취소


def test_번갈아_눌러도_마지막_요청의_상태가_남는다():
    delete(PLACE_A)
    for _ in range(3):
        assert put(PLACE_A).json()['favorited'] is True
        assert favorited(PLACE_A) is True
        assert delete(PLACE_A).json()['favorited'] is False
        assert favorited(PLACE_A) is False


# ── 장소마다 따로 ───────────────────────────────────────

def test_한_장소를_찜해도_다른_장소는_그대로():
    delete(PLACE_A)
    delete(PLACE_B)
    put(PLACE_A)
    assert favorited(PLACE_A) is True
    assert favorited(PLACE_B) is False


def test_한_장소의_찜을_취소해도_다른_장소의_찜은_남는다():
    put(PLACE_A)
    put(PLACE_B)
    delete(PLACE_A)
    assert favorited(PLACE_A) is False
    assert favorited(PLACE_B) is True


# ── 막을 것 ─────────────────────────────────────────────

@pytest.mark.parametrize('contentid', ['0000', 'abc', '99999999999999999999'])
@pytest.mark.parametrize('request_', [get, put, delete], ids=['GET', 'PUT', 'DELETE'])
def test_없는_장소는_세_경로_모두_404와_한국어_detail(request_, contentid):
    res = request_(contentid)
    assert res.status_code == 404
    assert res.json()['detail'] == PLACE_NOT_FOUND


def test_없는_장소를_찜하려_해도_찜_행이_생기지_않는다():
    put('0000')
    assert row_count('0000') == 0


# ── 다른 기능과의 관계 ──────────────────────────────────

def test_찜하거나_취소해도_일정에_담긴_장소는_그대로():
    trip = client.post('/api/trips', json={
        'title': '테스트-찜', 'start_date': '2026-12-01', 'end_date': '2026-12-02',
    })
    assert trip.status_code == 201
    trip_id = trip.json()['id']
    try:
        added = client.post(f'/api/trips/{trip_id}/places', json={'contentid': PLACE_A, 'day': 1})
        assert added.status_code == 201
        assert put(PLACE_A).json() == {'contentid': PLACE_A, 'favorited': True}
        assert delete(PLACE_A).json() == {'contentid': PLACE_A, 'favorited': False}
        places = client.get(f'/api/trips/{trip_id}').json()['places']
        assert [p['id'] for p in places] == [added.json()['id']]
    finally:
        client.delete(f'/api/trips/{trip_id}')


def test_장소_상세_응답에는_favorited가_없다():  # (가정) 상세는 TourAPI 컬럼만 담는다
    put(PLACE_A)
    body = client.get(f'/api/places/{PLACE_A}').json()
    assert 'favorited' not in body


def test_찜을_해도_장소_목록은_그대로():
    put(PLACE_A)
    body = client.get('/api/places').json()
    assert body['total'] == 638
    assert all('favorited' not in item for item in body['items'])
