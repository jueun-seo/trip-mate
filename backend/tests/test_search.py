# 검색 — spec/search.md 기준
# GET /api/places 에 q 쿼리를 더한다. 읽기만 하므로 데이터를 새로 만들지 않는다.
# 숫자는 시드한 638곳 기준이다. (가정)이 붙은 스펙 항목은 주석에 표시했다.

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

URL = '/api/places'

Q_TOO_LONG = '검색어는 50자 이하여야 합니다.'
PAGE_SIZE_ERROR = 'page는 1~1000000, size는 1~50이어야 합니다.'


def get_all(**params):
    """모든 페이지를 이어서 items를 돌려준다."""
    items, page = [], 1
    while True:
        body = client.get(URL, params={**params, 'page': page, 'size': 50}).json()
        items += body['items']
        if len(items) >= body['total'] or not body['items']:
            return items
        page += 1
        


# ── 검색어가 없으면 지금 목록과 같다 ────────────────────

def test_q_없이_호출하면_지금_목록과_같다():
    body = client.get(URL).json()
    assert body['total'] == 638
    assert body['size'] == 20
    assert len(body['items']) == 20


def test_빈_q는_검색_안_함():
    assert client.get(URL, params={'q': ''}).json()['total'] == 638


def test_공백만_있는_q는_검색_안_함():  # (가정)
    res = client.get(URL, params={'q': '   '})
    assert res.status_code == 200
    assert res.json()['total'] == 638


# ── 제목 검색 ───────────────────────────────────────────

def test_불국사를_검색하면_제목에_불국사가_든_4곳():
    body = client.get(URL, params={'q': '불국사'}).json()
    assert body['total'] == 4
    assert len(body['items']) == 4
    assert all('불국사' in i['title'] for i in body['items'])


def test_카페를_검색하면_11곳이고_모두_음식점():
    body = client.get(URL, params={'q': '카페'}).json()
    assert body['total'] == 11
    assert all('카페' in i['title'] for i in body['items'])
    assert all(i['contenttypeid'] == '39' for i in body['items'])


def test_앞뒤_공백은_지우고_찾는다():  # (가정)
    body = client.get(URL, params={'q': '  불국사 '}).json()
    assert body['total'] == 4


def test_찾는_칸은_제목_하나():  # (가정)
    # 주소(addr1)에만 들어 있는 낱말은 걸리지 않는다. "불국로"는 주소 10곳에 있고 제목에는 없다.
    assert client.get(URL, params={'q': '불국로'}).json()['total'] == 0


# ── 유형과 같이 쓰기 ────────────────────────────────────

def test_경주만_검색하면_205곳():
    assert client.get(URL, params={'q': '경주'}).json()['total'] == 205


def test_경주와_음식점을_같이_쓰면_10곳():
    body = client.get(URL, params={'q': '경주', 'contenttypeid': '39'}).json()
    assert body['total'] == 10
    assert all(i['contenttypeid'] == '39' for i in body['items'])
    assert all('경주' in i['title'] for i in body['items'])


# ── 페이지 · 정렬 ───────────────────────────────────────

def test_검색_결과도_페이지를_나눈다():
    body = client.get(URL, params={'q': '경주', 'page': 11}).json()
    assert body['total'] == 205
    assert len(body['items']) == 5  # 205 = 10 * 20 + 5


def test_검색_결과를_모두_이으면_중복_없이_total개이고_contentid_오름차순():
    ids = [i['contentid'] for i in get_all(q='경주')]
    assert len(ids) == 205
    assert len(set(ids)) == 205
    assert ids == sorted(ids)


def test_결과_범위를_넘은_page는_200과_빈_목록():
    res = client.get(URL, params={'q': '불국사', 'page': 2})
    assert res.status_code == 200
    body = res.json()
    assert body['total'] == 4
    assert body['items'] == []


# ── 결과가 없을 때 ──────────────────────────────────────

def test_일치하는_곳이_없으면_200과_total_0():
    res = client.get(URL, params={'q': 'zzzz'})
    assert res.status_code == 200
    body = res.json()
    assert body['total'] == 0
    assert body['items'] == []


# ── % · _ 는 글자 그대로 ────────────────────────────────

@pytest.mark.parametrize('q', ['%', '_', '경%', '불_사'])
def test_와일드카드_문자는_글자_그대로_찾는다(q):
    # 제목에 % · _ 가 든 장소가 없으므로 어느 것도 걸리면 안 된다.
    # (와일드카드로 해석하면 '%'는 638곳, '불_사'는 '불국사'를 잡는다)
    assert client.get(URL, params={'q': q}).json()['total'] == 0


# ── 대소문자 ────────────────────────────────────────────

def test_영문은_대소문자를_구분하지_않는다():  # (가정)
    titles = [i['title'] for i in get_all()]
    ascii_titles = [t for t in titles if any('a' <= c.lower() <= 'z' for c in t)]
    if not ascii_titles:
        pytest.skip('제목에 영문이 든 장소가 없다')
    word = next(
        (w for t in ascii_titles for w in t.split() if w.isascii() and w.isalpha()), None
    )
    if word is None:
        pytest.skip('영문 낱말만으로 된 제목 조각이 없다')
    lower = client.get(URL, params={'q': word.lower()}).json()['total']
    upper = client.get(URL, params={'q': word.upper()}).json()['total']
    assert lower == upper
    assert 1 <= lower < 638  # q가 무시되어 전체(638)가 나오는 경우는 통과가 아니다


# ── 막을 것 ─────────────────────────────────────────────

def test_q가_50자면_통과한다():
    res = client.get(URL, params={'q': '가' * 50})
    assert res.status_code == 200
    assert res.json()['total'] == 0


def test_q_앞뒤_공백은_길이에_세지_않는다():
    res = client.get(URL, params={'q': ' ' + '가' * 50 + ' '})
    assert res.status_code == 200


def test_q가_50자를_넘으면_400과_한국어_detail():
    res = client.get(URL, params={'q': '가' * 51})
    assert res.status_code == 400
    assert res.json()['detail'] == Q_TOO_LONG


def test_q가_정상이어도_page가_틀리면_page_메시지():
    # q 때문에 핸들러가 바뀌어도 page/size 메시지는 q 메시지로 덮이지 않아야 한다
    res = client.get(URL, params={'q': '불국사', 'page': 0})
    assert res.status_code == 400
    assert res.json()['detail'] == PAGE_SIZE_ERROR


def test_q가_있어도_잘못된_contenttypeid는_기존_메시지():
    res = client.get(URL, params={'q': '불국사', 'contenttypeid': '99'})
    assert res.status_code == 400
    assert '지원하지 않는 장소 유형' in res.json()['detail']
