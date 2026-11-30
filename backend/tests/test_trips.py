# 일정 — spec/trips.md 3 · 4 · 6절(주소와 응답 · 막을 것 · 완료 기준) 기준
# 일정은 처음으로 DB에 데이터를 만든다. 테스트가 만든 일정(과 담긴 장소)은 그 테스트가 끝날 때 지운다.
#  - 테스트가 만드는 일정의 제목은 모두 MARK로 시작한다. autouse 픽스처가 테스트 전후로 MARK 일정을 지운다.
#  - 사용자가 직접 만든 일정은 건드리지 않는다. 그래서 목록 검사는 "내가 만든 일정"만 골라서 본다.
# (가정)이 붙은 스펙 항목은 주석에 표시했다.

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from database import SessionLocal
from main import app

client = TestClient(app)

URL = '/api/trips'
MARK = '테스트-'

# 시드한 장소 (유형이 서로 다르고, 사진 없는 곳도 있다)
PLACE_A = '2744431'   # 오글오글오토캠핑장
PLACE_B = '125405'    # 토함산자연휴양림 (사진 없음)
PLACE_C = '1257271'   # 경주예술의전당

PLACE_ITEM_KEYS = {
    'contentid', 'contenttypeid', 'title', 'addr1', 'firstimage',
    'cpyrhtDivCd', 'mapx', 'mapy', 'modifiedtime',
}

TRIP_NOT_FOUND = '일정을 찾을 수 없습니다.'
PLACE_NOT_FOUND = '장소를 찾을 수 없습니다.'
ITEM_NOT_FOUND = '담은 장소를 찾을 수 없습니다.'
TITLE_ERROR = '제목은 1~50자여야 합니다.'
DATE_FORMAT_ERROR = '날짜는 YYYY-MM-DD 형식이어야 합니다.'
DATE_ORDER_ERROR = '종료일은 시작일과 같거나 뒤여야 합니다.'
TOO_LONG_ERROR = '일정은 최대 30일까지 만들 수 있습니다.'
SHRINK_ERROR = '줄어드는 날에 담은 장소가 있어 기간을 줄일 수 없습니다.'
DAY_ERROR = '며칠째는 1부터 일정 일수까지여야 합니다.'
DUPLICATE_ERROR = '이미 그 날에 담은 장소입니다.'


# ── 정리 · 도우미 ───────────────────────────────────────

def _sweep():
    """제목이 MARK로 시작하는 일정을 모두 지운다. 담긴 장소는 일정과 함께 지워진다."""
    res = client.get(URL)
    if res.status_code != 200 or not isinstance(res.json(), list):
        return
    for trip in res.json():
        if trip['title'].startswith(MARK):
            client.delete(f"{URL}/{trip['id']}")


@pytest.fixture(autouse=True)
def clean_trips():
    _sweep()
    yield
    _sweep()


def make_trip(title='일정', start='2026-12-01', end='2026-12-03'):
    res = client.post(URL, json={'title': MARK + title, 'start_date': start, 'end_date': end})
    assert res.status_code == 201, res.text
    return res.json()


def add_place(trip_id, contentid, day):
    return client.post(f'{URL}/{trip_id}/places', json={'contentid': contentid, 'day': day})


def get_trip(trip_id):
    res = client.get(f'{URL}/{trip_id}')
    assert res.status_code == 200, res.text
    return res.json()


def my_trips():
    res = client.get(URL)
    assert res.status_code == 200, res.text
    return [t for t in res.json() if t['title'].startswith(MARK)]


def row_count(sql, **params):
    with SessionLocal() as db:
        return db.execute(text(sql), params).scalar_one()


# ── 만들기 ──────────────────────────────────────────────

def test_일정을_만들면_201과_빈_places():
    res = client.post(URL, json={'title': MARK + '경주 1박 2일', 'start_date': '2026-12-01', 'end_date': '2026-12-02'})
    assert res.status_code == 201
    body = res.json()
    assert set(body) == {'id', 'title', 'start_date', 'end_date', 'places'}
    assert isinstance(body['id'], int)
    assert body['title'] == MARK + '경주 1박 2일'
    assert body['start_date'] == '2026-12-01'
    assert body['end_date'] == '2026-12-02'
    assert body['places'] == []


def test_만든_일정은_목록에_나타난다():
    trip = make_trip('목록 확인')
    rows = [t for t in my_trips() if t['id'] == trip['id']]
    assert len(rows) == 1
    assert set(rows[0]) == {'id', 'title', 'start_date', 'end_date', 'place_count'}
    assert rows[0]['place_count'] == 0


def test_제목_앞뒤_공백은_지운다():  # (가정)
    res = client.post(URL, json={'title': f'  {MARK}공백  ', 'start_date': '2026-12-01', 'end_date': '2026-12-01'})
    assert res.status_code == 201
    assert res.json()['title'] == MARK + '공백'


def test_제목이_50자면_만들_수_있다():  # (가정)
    title = MARK + '가' * (50 - len(MARK))
    assert len(title) == 50
    res = client.post(URL, json={'title': title, 'start_date': '2026-12-01', 'end_date': '2026-12-01'})
    assert res.status_code == 201


def test_하루짜리_일정을_만들_수_있다():
    trip = make_trip('하루', start='2026-12-01', end='2026-12-01')
    assert trip['start_date'] == trip['end_date']


def test_30일_일정을_만들_수_있다():  # (가정)
    make_trip('30일', start='2026-12-01', end='2026-12-30')


def test_지난_날짜도_만들_수_있다():
    trip = make_trip('지난 여행', start='2000-01-01', end='2000-01-03')
    assert trip['start_date'] == '2000-01-01'


def test_같은_제목의_일정도_만들_수_있다():
    first = make_trip('같은 제목')
    second = make_trip('같은 제목')
    assert first['id'] != second['id']


# ── 만들기 · 막을 것 ────────────────────────────────────

@pytest.mark.parametrize('payload', [
    {'title': '', 'start_date': '2026-12-01', 'end_date': '2026-12-02'},
    {'title': '   ', 'start_date': '2026-12-01', 'end_date': '2026-12-02'},
    {'title': MARK + '가' * 50, 'start_date': '2026-12-01', 'end_date': '2026-12-02'},   # 51자 넘음
    {'start_date': '2026-12-01', 'end_date': '2026-12-02'},                              # 제목 없음 (가정)
])
def test_제목이_잘못되면_400(payload):
    res = client.post(URL, json=payload)
    assert res.status_code == 400
    assert res.json()['detail'] == TITLE_ERROR


@pytest.mark.parametrize('start, end', [
    ('2026/12/01', '2026-12-02'),
    ('abc', '2026-12-02'),
    ('2026-13-01', '2026-12-02'),
    ('2026-02-30', '2026-12-02'),
    ('2026-12-01', '12-02'),
    ('2026-12-01', None),     # 값이 빠짐 (가정)
    (None, '2026-12-02'),
])
def test_날짜_형식이_잘못되면_400(start, end):
    payload = {'title': MARK + '날짜'}
    if start is not None:
        payload['start_date'] = start
    if end is not None:
        payload['end_date'] = end
    res = client.post(URL, json=payload)
    assert res.status_code == 400
    assert res.json()['detail'] == DATE_FORMAT_ERROR


def test_종료일이_시작일보다_앞이면_400이고_일정이_만들어지지_않는다():
    before = len(my_trips())
    res = client.post(URL, json={'title': MARK + '거꾸로', 'start_date': '2026-12-02', 'end_date': '2026-12-01'})
    assert res.status_code == 400
    assert res.json()['detail'] == DATE_ORDER_ERROR
    assert len(my_trips()) == before


def test_31일_일정은_400():  # (가정)
    res = client.post(URL, json={'title': MARK + '길다', 'start_date': '2026-12-01', 'end_date': '2026-12-31'})
    assert res.status_code == 400
    assert res.json()['detail'] == TOO_LONG_ERROR


# ── 목록 ────────────────────────────────────────────────

def test_목록은_시작일_오름차순이고_같으면_id_오름차순():  # (가정)
    late = make_trip('늦음', start='1991-03-01', end='1991-03-02')
    early = make_trip('이름 뒤', start='1991-01-01', end='1991-01-02')
    early2 = make_trip('이름 앞', start='1991-01-01', end='1991-01-02')
    mine = {late['id'], early['id'], early2['id']}
    ids = [t['id'] for t in client.get(URL).json() if t['id'] in mine]
    assert ids == [early['id'], early2['id'], late['id']]


def test_목록의_place_count는_담긴_장소_수():  # (가정)
    trip = make_trip('개수')
    add_place(trip['id'], PLACE_A, 1)
    add_place(trip['id'], PLACE_A, 2)
    add_place(trip['id'], PLACE_B, 2)
    row = next(t for t in my_trips() if t['id'] == trip['id'])
    assert row['place_count'] == 3


# ── 하나 가져오기 ───────────────────────────────────────

def test_일정_하나를_가져온다():
    trip = make_trip('하나')
    assert get_trip(trip['id']) == trip


def test_담긴_장소는_day_순이고_같은_날은_담은_순서():
    trip = make_trip('순서')
    a2 = add_place(trip['id'], PLACE_A, 2).json()
    b1 = add_place(trip['id'], PLACE_B, 1).json()
    a1 = add_place(trip['id'], PLACE_A, 1).json()
    places = get_trip(trip['id'])['places']
    assert [p['id'] for p in places] == [b1['id'], a1['id'], a2['id']]
    assert [p['day'] for p in places] == [1, 1, 2]


@pytest.mark.parametrize('trip_id', ['999999999', '0', 'abc', '99999999999999999999'])
def test_없는_일정은_404와_한국어_detail(trip_id):
    res = client.get(f'{URL}/{trip_id}')
    assert res.status_code == 404
    assert res.json()['detail'] == TRIP_NOT_FOUND


# ── 고치기 ──────────────────────────────────────────────

def test_고치면_제목과_날짜가_바뀐다():
    trip = make_trip('고치기 전', start='2026-12-01', end='2026-12-02')
    res = client.put(f"{URL}/{trip['id']}", json={
        'title': MARK + '고친 뒤', 'start_date': '2026-12-05', 'end_date': '2026-12-08',
    })
    assert res.status_code == 200
    body = res.json()
    assert body['id'] == trip['id']
    assert body['title'] == MARK + '고친 뒤'
    assert body['start_date'] == '2026-12-05'
    assert body['end_date'] == '2026-12-08'
    assert get_trip(trip['id']) == body


def test_고쳐도_담긴_장소는_그대로():
    trip = make_trip('유지', start='2026-12-01', end='2026-12-03')
    added = add_place(trip['id'], PLACE_A, 2).json()
    res = client.put(f"{URL}/{trip['id']}", json={
        'title': MARK + '유지2', 'start_date': '2026-12-01', 'end_date': '2026-12-05',
    })
    assert res.status_code == 200
    assert [p['id'] for p in res.json()['places']] == [added['id']]


def test_시작일을_바꿔도_담긴_장소의_day는_그대로():
    trip = make_trip('미루기', start='2026-12-01', end='2026-12-03')
    add_place(trip['id'], PLACE_A, 1)
    res = client.put(f"{URL}/{trip['id']}", json={
        'title': MARK + '미루기', 'start_date': '2026-12-02', 'end_date': '2026-12-04',
    })
    assert res.status_code == 200
    assert [p['day'] for p in res.json()['places']] == [1]


def test_담긴_장소가_없는_날로_기간을_줄이면_된다():
    trip = make_trip('줄이기', start='2026-12-01', end='2026-12-03')
    add_place(trip['id'], PLACE_A, 1)
    res = client.put(f"{URL}/{trip['id']}", json={
        'title': MARK + '줄이기', 'start_date': '2026-12-01', 'end_date': '2026-12-02',
    })
    assert res.status_code == 200
    assert res.json()['end_date'] == '2026-12-02'


def test_줄어드는_날에_담은_장소가_있으면_400이고_바뀌지_않는다():  # (가정)
    trip = make_trip('못 줄임', start='2026-12-01', end='2026-12-03')
    add_place(trip['id'], PLACE_A, 3)
    res = client.put(f"{URL}/{trip['id']}", json={
        'title': MARK + '바뀌면 안 됨', 'start_date': '2026-12-01', 'end_date': '2026-12-02',
    })
    assert res.status_code == 400
    assert res.json()['detail'] == SHRINK_ERROR
    after = get_trip(trip['id'])
    assert after['title'] == MARK + '못 줄임'
    assert after['end_date'] == '2026-12-03'


def test_시작일을_당겨_일수가_줄어도_줄어드는_날에_담은_장소가_있으면_400():  # (가정)
    trip = make_trip('당기기', start='2026-12-01', end='2026-12-03')
    add_place(trip['id'], PLACE_A, 3)
    res = client.put(f"{URL}/{trip['id']}", json={
        'title': MARK + '당기기', 'start_date': '2026-12-02', 'end_date': '2026-12-03',
    })
    assert res.status_code == 400
    assert res.json()['detail'] == SHRINK_ERROR


def test_고칠_때도_입력_검사는_같다():
    trip = make_trip('검사')
    ok = {'title': MARK + '검사', 'start_date': '2026-12-01', 'end_date': '2026-12-02'}
    cases = [
        ({**ok, 'title': ''}, TITLE_ERROR),
        ({**ok, 'start_date': 'abc'}, DATE_FORMAT_ERROR),
        ({**ok, 'start_date': '2026-12-03'}, DATE_ORDER_ERROR),
        ({**ok, 'end_date': '2027-01-31'}, TOO_LONG_ERROR),
    ]
    for payload, detail in cases:
        res = client.put(f"{URL}/{trip['id']}", json=payload)
        assert res.status_code == 400, payload
        assert res.json()['detail'] == detail


@pytest.mark.parametrize('trip_id', ['999999999', 'abc', '99999999999999999999'])
def test_없는_일정을_고치면_404(trip_id):
    res = client.put(f'{URL}/{trip_id}', json={
        'title': MARK + '없음', 'start_date': '2026-12-01', 'end_date': '2026-12-02',
    })
    assert res.status_code == 404
    assert res.json()['detail'] == TRIP_NOT_FOUND


def test_없는_일정은_입력이_틀려도_404가_먼저():  # (가정) 확인 순서
    res = client.put(f'{URL}/999999999', json={'title': '', 'start_date': 'abc', 'end_date': 'abc'})
    assert res.status_code == 404
    assert res.json()['detail'] == TRIP_NOT_FOUND


# ── 지우기 ──────────────────────────────────────────────

def test_지우면_204이고_본문이_없고_일정이_사라진다():
    trip = make_trip('지울 일정')
    res = client.delete(f"{URL}/{trip['id']}")
    assert res.status_code == 204
    assert res.content == b''
    assert client.get(f"{URL}/{trip['id']}").status_code == 404
    assert trip['id'] not in [t['id'] for t in client.get(URL).json()]


def test_일정을_지우면_담긴_장소도_함께_지워진다():
    trip = make_trip('함께 지움')
    add_place(trip['id'], PLACE_A, 1)
    add_place(trip['id'], PLACE_B, 2)
    assert row_count('select count(*) from trip_places where trip_id = :i', i=trip['id']) == 2
    assert client.delete(f"{URL}/{trip['id']}").status_code == 204
    assert row_count('select count(*) from trip_places where trip_id = :i', i=trip['id']) == 0


def test_일정을_지워도_다른_일정에_담은_같은_장소는_남는다():
    one = make_trip('하나')
    two = make_trip('둘')
    add_place(one['id'], PLACE_A, 1)
    kept = add_place(two['id'], PLACE_A, 1).json()
    assert client.delete(f"{URL}/{one['id']}").status_code == 204
    assert [p['id'] for p in get_trip(two['id'])['places']] == [kept['id']]


def test_일정을_지워도_장소_자체는_남는다():
    trip = make_trip('장소는 남음')
    add_place(trip['id'], PLACE_A, 1)
    client.delete(f"{URL}/{trip['id']}")
    assert client.get(f'/api/places/{PLACE_A}').status_code == 200


@pytest.mark.parametrize('trip_id', ['999999999', 'abc', '99999999999999999999'])
def test_없는_일정을_지우면_404(trip_id):
    res = client.delete(f'{URL}/{trip_id}')
    assert res.status_code == 404
    assert res.json()['detail'] == TRIP_NOT_FOUND


# ── 장소 담기 ───────────────────────────────────────────

def test_담으면_201과_담긴_항목을_돌려준다():
    trip = make_trip('담기')
    res = add_place(trip['id'], PLACE_A, 2)
    assert res.status_code == 201
    body = res.json()
    assert set(body) == {'id', 'day', 'place'}
    assert body['day'] == 2
    assert set(body['place']) == PLACE_ITEM_KEYS     # overview 없음
    assert body['place']['contentid'] == PLACE_A


def test_담은_장소가_일정_상세에_보인다():
    trip = make_trip('보임')
    added = add_place(trip['id'], PLACE_C, 1).json()
    assert get_trip(trip['id'])['places'] == [added]


def test_사진_없는_장소도_담을_수_있다():
    trip = make_trip('사진 없음')
    body = add_place(trip['id'], PLACE_B, 1).json()
    assert body['place']['firstimage'] is None


def test_같은_날_같은_장소를_또_담으면_409():
    trip = make_trip('중복')
    assert add_place(trip['id'], PLACE_A, 1).status_code == 201
    res = add_place(trip['id'], PLACE_A, 1)
    assert res.status_code == 409
    assert res.json()['detail'] == DUPLICATE_ERROR
    assert len(get_trip(trip['id'])['places']) == 1


def test_다른_날에는_같은_장소를_담을_수_있다():
    trip = make_trip('다른 날')
    assert add_place(trip['id'], PLACE_A, 1).status_code == 201
    assert add_place(trip['id'], PLACE_A, 2).status_code == 201


def test_다른_일정에는_같은_날_같은_장소를_담을_수_있다():
    one = make_trip('하나')
    two = make_trip('둘')
    assert add_place(one['id'], PLACE_A, 1).status_code == 201
    assert add_place(two['id'], PLACE_A, 1).status_code == 201


def test_마지막_날에도_담을_수_있다():
    trip = make_trip('마지막 날', start='2026-12-01', end='2026-12-03')
    assert add_place(trip['id'], PLACE_A, 3).status_code == 201


@pytest.mark.parametrize('day', [0, -1, 4, 'abc', 1.5, None])
def test_며칠째가_범위_밖이거나_숫자가_아니면_400(day):
    trip = make_trip('범위', start='2026-12-01', end='2026-12-03')   # 3일
    payload = {'contentid': PLACE_A}
    if day is not None:
        payload['day'] = day
    res = client.post(f"{URL}/{trip['id']}/places", json=payload)
    assert res.status_code == 400
    assert res.json()['detail'] == DAY_ERROR
    assert get_trip(trip['id'])['places'] == []


@pytest.mark.parametrize('contentid', ['0000', 'abc', '99999999999999999999'])
def test_없는_장소를_담으면_404(contentid):
    trip = make_trip('없는 장소')
    res = add_place(trip['id'], contentid, 1)
    assert res.status_code == 404
    assert res.json()['detail'] == PLACE_NOT_FOUND


@pytest.mark.parametrize('trip_id', ['999999999', 'abc', '99999999999999999999'])
def test_없는_일정에_담으면_404(trip_id):
    res = add_place(trip_id, PLACE_A, 1)
    assert res.status_code == 404
    assert res.json()['detail'] == TRIP_NOT_FOUND


def test_확인_순서는_일정_입력_장소_중복_순():  # (가정)
    trip = make_trip('순서')
    # 없는 일정이면 day가 틀려도 404
    res = add_place('999999999', PLACE_A, 0)
    assert (res.status_code, res.json()['detail']) == (404, TRIP_NOT_FOUND)
    # 입력 오류(400)가 없는 장소(404)보다 먼저
    res = add_place(trip['id'], '0000', 0)
    assert (res.status_code, res.json()['detail']) == (400, DAY_ERROR)
    # 없는 장소(404)가 중복(409)보다 먼저 — 중복 검사는 장소가 있을 때만
    assert add_place(trip['id'], PLACE_A, 1).status_code == 201
    assert add_place(trip['id'], '0000', 1).status_code == 404


# ── 장소 빼기 ───────────────────────────────────────────

def test_빼면_204이고_그_항목만_사라진다():
    trip = make_trip('빼기')
    keep = add_place(trip['id'], PLACE_A, 1).json()
    drop = add_place(trip['id'], PLACE_B, 1).json()
    res = client.delete(f"{URL}/{trip['id']}/places/{drop['id']}")
    assert res.status_code == 204
    assert res.content == b''
    assert [p['id'] for p in get_trip(trip['id'])['places']] == [keep['id']]


def test_다른_날에_담은_같은_장소는_빼도_남는다():
    trip = make_trip('다른 날 남음')
    day1 = add_place(trip['id'], PLACE_A, 1).json()
    day2 = add_place(trip['id'], PLACE_A, 2).json()
    assert client.delete(f"{URL}/{trip['id']}/places/{day1['id']}").status_code == 204
    assert [p['id'] for p in get_trip(trip['id'])['places']] == [day2['id']]


def test_뺀_장소는_다시_담을_수_있다():
    trip = make_trip('다시 담기')
    item = add_place(trip['id'], PLACE_A, 1).json()
    client.delete(f"{URL}/{trip['id']}/places/{item['id']}")
    assert add_place(trip['id'], PLACE_A, 1).status_code == 201


def test_다른_일정의_항목을_빼려_하면_404이고_항목은_남는다():
    one = make_trip('하나')
    two = make_trip('둘')
    item = add_place(one['id'], PLACE_A, 1).json()
    res = client.delete(f"{URL}/{two['id']}/places/{item['id']}")
    assert res.status_code == 404
    assert res.json()['detail'] == ITEM_NOT_FOUND
    assert [p['id'] for p in get_trip(one['id'])['places']] == [item['id']]


@pytest.mark.parametrize('item_id', ['999999999', 'abc', '99999999999999999999'])
def test_없는_항목을_빼면_404(item_id):
    trip = make_trip('없는 항목')
    res = client.delete(f"{URL}/{trip['id']}/places/{item_id}")
    assert res.status_code == 404
    assert res.json()['detail'] == ITEM_NOT_FOUND


def test_없는_일정에서_빼면_일정_404():
    res = client.delete(f'{URL}/999999999/places/1')
    assert res.status_code == 404
    assert res.json()['detail'] == TRIP_NOT_FOUND


# ── 다른 API는 그대로 ───────────────────────────────────

def test_일정을_추가해도_장소_목록은_그대로():
    res = client.get('/api/places')
    assert res.status_code == 200
    assert res.json()['total'] == 638
