# 장소 목록 — spec/placelist.md 3절(백엔드 스펙) 기준
# 읽기만 하는 기능이라 데이터를 새로 만들지 않는다. 시드한 638곳에 기댄다.

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

URL = '/api/places'

ITEM_KEYS = {
    'contentid', 'contenttypeid', 'title', 'addr1', 'firstimage',
    'cpyrhtDivCd', 'mapx', 'mapy', 'modifiedtime',
}


# ── 핵심 ────────────────────────────────────────────────

def test_파라미터_없이_호출하면_200():
    res = client.get(URL)
    assert res.status_code == 200


def test_파라미터_없이_호출하면_total이_638():
    assert client.get(URL).json()['total'] == 638


def test_없는_contenttypeid는_400():
    res = client.get(URL, params={'contenttypeid': '99'})
    assert res.status_code == 400
    assert isinstance(res.json()['detail'], str)
    assert '지원하지 않는 장소 유형' in res.json()['detail']


# ── 응답 모양 ───────────────────────────────────────────

def test_기본_응답은_1페이지_20개():
    body = client.get(URL).json()
    assert set(body) == {'total', 'page', 'size', 'items'}
    assert body['page'] == 1
    assert body['size'] == 20
    assert len(body['items']) == 20


def test_item은_spec_필드만_있고_overview가_없다():
    item = client.get(URL).json()['items'][0]
    assert set(item) == ITEM_KEYS
    assert 'overview' not in item


# ── 유형 필터 ───────────────────────────────────────────

@pytest.mark.parametrize('typeid, expected', [
    ('39', 214), ('12', 208), ('32', 95), ('28', 49),
    ('14', 32), ('38', 32), ('15', 7), ('25', 1),
])
def test_유형별_total(typeid, expected):
    body = client.get(URL, params={'contenttypeid': typeid}).json()
    assert body['total'] == expected
    assert all(i['contenttypeid'] == typeid for i in body['items'])


# ── 페이지 ──────────────────────────────────────────────

def test_마지막_페이지는_나머지_개수():
    # 638 = 31 * 20 + 18
    body = client.get(URL, params={'page': 32}).json()
    assert len(body['items']) == 18


def test_전_페이지를_이으면_중복_없이_638개이고_contentid_오름차순():
    ids = []
    for page in range(1, 33):
        ids += [i['contentid'] for i in client.get(URL, params={'page': page}).json()['items']]
    assert len(ids) == 638
    assert len(set(ids)) == 638
    assert ids == sorted(ids)


def test_범위를_넘은_page는_200과_빈_목록():
    res = client.get(URL, params={'page': 999})
    assert res.status_code == 200
    body = res.json()
    assert body['items'] == []
    assert body['total'] == 638


# ── 잘못된 값 ───────────────────────────────────────────

@pytest.mark.parametrize('params', [
    {'page': '0'}, {'size': '0'}, {'size': '51'}, {'page': 'abc'},
])
def test_잘못된_page_size는_400과_한국어_detail(params):
    res = client.get(URL, params=params)
    assert res.status_code == 400
    assert res.json()['detail'] == 'page는 1 이상, size는 1~50이어야 합니다.'
