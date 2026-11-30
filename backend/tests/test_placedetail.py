# 장소 상세 — spec/placedetail.md 3 · 4절(주소와 응답 · 막을 것) 기준
# GET /api/places/{contentid}. 읽기만 하므로 데이터를 새로 만들지 않는다.
# 화면(2절의 사진 · 더 보기 · 날짜 · 목록으로 등)은 프론트라서 테스트가 없다. 브라우저에서 확인한다.

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

LIST_URL = '/api/places'
NOT_FOUND = '장소를 찾을 수 없습니다.'

DETAIL_KEYS = {
    'contentid', 'contenttypeid', 'title', 'addr1', 'firstimage',
    'cpyrhtDivCd', 'mapx', 'mapy', 'modifiedtime', 'overview',
}

# 시드 원본. 상세가 overview를 가공 없이 돌려주는지 비교하는 데만 쓴다.
SEED = {
    p['contentid']: p
    for p in json.loads(
        (Path(__file__).resolve().parents[2] / 'data' / 'places.json').read_text(encoding='utf-8')
    )
}


def detail(contentid):
    return client.get(f'{LIST_URL}/{contentid}')


def all_list_items():
    items, page = [], 1
    while True:
        body = client.get(LIST_URL, params={'page': page, 'size': 50}).json()
        items += body['items']
        if len(items) >= body['total'] or not body['items']:
            return items
        page += 1


# ── 핵심 ────────────────────────────────────────────────

def test_있는_contentid는_200과_장소_하나():
    res = detail('2744431')
    assert res.status_code == 200
    assert res.json()['contentid'] == '2744431'


def test_없는_contentid는_404와_한국어_detail():
    res = detail('0000')
    assert res.status_code == 404
    assert res.json()['detail'] == NOT_FOUND


# ── 응답 모양 ───────────────────────────────────────────

def test_응답은_목록_item_필드에_overview가_더해진_것():
    body = detail('2744431').json()
    assert set(body) == DETAIL_KEYS
    assert isinstance(body['overview'], str)
    assert body['overview'] != ''


def test_응답은_total_items로_감싸지_않고_장소_하나():
    res = detail('2744431')
    assert res.status_code == 200  # 404 오류 본문이 우연히 통과하지 않게
    body = res.json()
    assert 'total' not in body
    assert 'items' not in body


def test_상세_값은_시드와_같다_TourAPI_그대로():
    seed = SEED['2744431']
    body = detail('2744431').json()
    for key in DETAIL_KEYS:
        assert body[key] == seed[key], key


def test_상세는_목록_item과_overview_말고_같다():
    for item in all_list_items()[:5]:
        body = detail(item['contentid']).json()
        assert {k: v for k, v in body.items() if k != 'overview'} == item


# ── 사진 없음 ───────────────────────────────────────────

def test_사진이_없는_장소는_firstimage와_cpyrhtDivCd가_null():
    no_photo = next(i for i in all_list_items() if i['firstimage'] is None)
    body = detail(no_photo['contentid']).json()
    assert body['firstimage'] is None
    assert body['cpyrhtDivCd'] is None


def test_사진이_있는_장소는_firstimage와_cpyrhtDivCd가_있다():
    with_photo = next(i for i in all_list_items() if i['firstimage'])
    body = detail(with_photo['contentid']).json()
    assert body['firstimage']
    assert body['cpyrhtDivCd'] in ('Type1', 'Type3')


# ── 설명은 가공하지 않는다 ──────────────────────────────

def test_설명의_줄바꿈을_그대로_돌려준다():
    # 줄바꿈이 있는 설명은 638곳 중 164곳
    cid = next(c for c, p in SEED.items() if '\n' in p['overview'])
    body = detail(cid).json()
    assert '\n' in body['overview']
    assert body['overview'] == SEED[cid]['overview']


def test_설명의_꺾쇠_문자를_그대로_돌려준다():
    # '<'가 든 설명은 6곳. 서버는 HTML을 지우거나 바꾸지 않는다
    cid = next(c for c, p in SEED.items() if '<' in p['overview'])
    body = detail(cid).json()
    assert '<' in body['overview']
    assert body['overview'] == SEED[cid]['overview']


def test_가장_긴_설명도_잘리지_않고_전부_온다():
    # 500자 접기는 화면 규칙이다. 서버는 자르지 않는다
    cid = max(SEED, key=lambda c: len(SEED[c]['overview']))
    body = detail(cid).json()
    assert len(body['overview']) == len(SEED[cid]['overview'])
    assert len(body['overview']) > 500


# ── 시드 장소는 모두 조회된다 ───────────────────────────

@pytest.mark.parametrize('typeid', ['12', '14', '15', '25', '28', '32', '38', '39'])
def test_유형마다_한_곳씩_상세가_조회된다(typeid):
    cid = next(c for c, p in SEED.items() if p['contenttypeid'] == typeid)
    res = detail(cid)
    assert res.status_code == 200
    assert res.json()['contenttypeid'] == typeid


def test_목록의_첫_곳과_마지막_곳이_상세로_조회된다():
    items = all_list_items()
    for item in (items[0], items[-1]):
        assert detail(item['contentid']).status_code == 200


# ── 막을 것 ─────────────────────────────────────────────

@pytest.mark.parametrize('contentid', [
    '0000',                       # 형식은 맞지만 없는 번호
    'abc',                        # 숫자가 아닌 값도 "없는 장소"
    '99999999999999999999',       # 아주 큰 수도 500이 아니라 404
    '2744431x',                   # 있는 번호에 글자가 붙은 값
])
def test_없는_contentid는_모두_404와_같은_메시지(contentid):
    res = detail(contentid)
    assert res.status_code == 404
    assert res.json()['detail'] == NOT_FOUND


def test_없는_장소는_400이_아니다():
    # 형식이 틀린 쿼리 값은 400(placelist.md), 없는 장소는 404로 구분한다
    assert detail('0000').status_code != 400


def test_상세를_추가해도_목록은_그대로():
    res = client.get(LIST_URL)
    assert res.status_code == 200
    assert res.json()['total'] == 638
