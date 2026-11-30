# 장소 목록 (placelist)

## 1. 목적 · 범위

경주 장소 638곳을 유형별로 나눠 페이지 단위로 보여 준다.

- 이번 범위: 목록 조회, 유형 필터, 페이지 이동
- 범위 밖: 상세(`placedetail.md`), 제목 검색, 지도, 로그인

## 2. API 계약 (서버 · 프론트 공통)

두 관점이 만나는 곳이다. 응답 모양은 여기에만 쓰고, 3 · 4절은 이 절을 참조한다.

### `GET /api/places`

| 쿼리 | 타입 | 기본값 | 설명 |
|---|---|---|---|
| `contenttypeid` | 문자열 | 없음(전체) | 12 · 14 · 15 · 25 · 28 · 32 · 38 · 39 중 하나 |
| `page` | 정수 | 1 | 1 이상 |
| `size` | 정수 | 20 | 1 이상 50 이하 |

응답 `200`:

```json
{
  "total": 214,
  "page": 1,
  "size": 20,
  "items": [
    {
      "contentid": "2744431",
      "contenttypeid": "28",
      "title": "...",
      "addr1": "...",
      "firstimage": "https://tong.visitkorea.or.kr/...jpg",
      "cpyrhtDivCd": "Type3",
      "mapx": "129.0624933190",
      "mapy": "35.7607029292",
      "modifiedtime": "20261120154143"
    }
  ]
}
```

- `total`은 필터를 적용한 전체 개수다. 전체 페이지 수는 응답에 없고, 프론트가 `ceil(total / size)`로 계산한다
- 키 이름 · 값은 TourAPI 그대로다(`cpyrhtDivCd` 대문자 그대로, `mapx`/`mapy`는 문자열)
- `overview`는 목록에 넣지 않는다
- `firstimage`는 빈 문자열일 수 있고, 그때 `cpyrhtDivCd`도 빈 문자열이다
- 유형 이름(관광지 등)은 응답에 없다. 프론트가 가진다

오류 — `detail`은 항상 한국어 문자열이다(`api()`가 그대로 오류로 던진다):

| 상황 | 상태 | detail |
|---|---|---|
| 허용되지 않는 `contenttypeid` | 400 | "지원하지 않는 장소 유형입니다." |
| `page` < 1 또는 `size` 범위 밖(숫자가 아닌 값 포함) | 400 | "page는 1 이상, size는 1~50이어야 합니다." |

범위를 넘은 `page`는 오류가 아니라 `items: []`(`total`은 그대로)를 돌려준다.

## 3. 백엔드 스펙

계약을 지키는 쪽. 이 절만 읽고 구현 · 테스트할 수 있어야 한다.

### 파일

| 파일 | 할 일 |
|---|---|
| `schemas.py` | `PlaceItem`(2절 item 필드, `overview` 없음) · `PlaceListResponse`(`total` · `page` · `size` · `items`) |
| `routers/places.py` | `GET /api/places` (`APIRouter(prefix="/api/places")`) |
| `main.py` | 라우터 등록, 422 오류 핸들러 |
| `tests/test_places.py` | 아래 테스트 항목 |

### 규칙

- 정렬: `Place.contentid` 오름차순. 페이지 사이 중복 · 누락이 없도록 고정한다
- `total`: 유형 필터를 적용한 `count`
- 조회: `offset = (page - 1) * size`, `limit = size`
- `overview` 제외: 응답 모델(`PlaceItem`)에 필드가 없으면 직렬화에서 빠진다. 쿼리에서 따로 빼지 않는다
- 허용 유형: `12 · 14 · 15 · 25 · 28 · 32 · 38 · 39`을 `Literal`로 선언한다

### 검증과 오류

- 쿼리 검증은 FastAPI에 맡긴다: `page: int = Query(1, ge=1)`, `size: int = Query(20, ge=1, le=50)`, `contenttypeid: Literal[...] | None`
- FastAPI 기본 422의 `detail`은 영어 배열이라 `api()`가 읽을 수 없다. `main.py`에 `RequestValidationError` 핸들러를 두고, **상태 400**으로 바꿔 돌려준다. 오류 위치(`loc`)가 `contenttypeid`이면 유형 메시지를, 그 밖(`page` · `size`)이면 범위 메시지를 한국어 문자열 `detail`로 쓴다

### 테스트 (`backend/`에서 `uv run pytest -q`, 시드한 638곳 기준)

- 필터 없이 `total`이 638
- 유형별 `total`: 39→214 · 12→208 · 32→95 · 28→49 · 14→32 · 38→32 · 15→7 · 25→1
- `size=20`일 때 1페이지 `items`가 20개, 마지막 페이지는 나머지 개수
- 페이지를 모두 이으면 중복 없이 638개
- 범위를 넘은 `page`는 200과 `items: []`
- 잘못된 `contenttypeid` · `page=0` · `size=0` · `size=51` · `page=abc`는 400과 한국어 `detail`
- 응답 item에 `overview`가 없다

읽기만 하는 기능이라 테스트가 데이터를 새로 만들지 않는다.

## 4. 프론트엔드 스펙

계약을 보여 주는 쪽. 이 절만 읽고 구현 · 브라우저 확인을 할 수 있어야 한다.

### 경로 · 파일

| 경로 | 파일 | 화면 |
|---|---|---|
| `/places` | `src/routes/PlaceList.jsx` | 장소 카드 목록 |

- 라우터에 `/places`를 등록한다
- 서버 요청은 `src/api.js`의 `api()`로만 한다: `api("/api/places?contenttypeid=39&page=2")`

### 상태

| 값 | 둘 곳 | 비고 |
|---|---|---|
| `contenttypeid` · `page` | 주소창 쿼리 (`useSearchParams`) | `/places?contenttypeid=39&page=2`. 새로고침해도 유지. 없으면 전체 · 1페이지 |
| 응답 `items` · `total` | 컴포넌트 상태 | 쿼리가 바뀔 때마다 다시 요청 |
| 로딩 · 오류 | 컴포넌트 상태 | |

- 유형을 바꾸면 `page`는 1로 돌아간다
- 전체 페이지 수 = `ceil(total / size)` (`size`는 기본 20을 쓰고 주소창에는 두지 않는다)

### 화면

- 위쪽: 유형 선택 — "전체" + 유형 8개
- 카드(Bootstrap `card`): 사진 · 제목 · 주소(`addr1`) · 유형 이름
- 아래쪽: 이전 / 다음 버튼과 "현재/전체 페이지". 첫 페이지에서 이전, 마지막 페이지에서 다음은 비활성
- 상태별 화면
  - 불러오는 중: "불러오는 중..."
  - 결과 없음: "조건에 맞는 장소가 없습니다."
  - 오류: 서버 `detail` 그대로 표시

### 표시 규칙

- 유형 이름은 프론트가 가진다: 12 관광지 · 14 문화시설 · 15 축제 · 25 여행코스 · 28 레포츠 · 32 숙박 · 38 쇼핑 · 39 음식점
- 사진이 있으면(`firstimage`가 비어 있지 않음) 카드에 "사진: 한국관광공사"를 함께 보인다 (`cpyrhtDivCd`가 Type1 · Type3 모두 출처 표시 대상)
- 사진이 없으면(638곳 중 156곳) 출처를 보이지 않고, 자리 표시 이미지(bootstrap-icons)를 보인다

### 브라우저 확인

서버(`uv run fastapi dev`)와 프론트(`npm run dev`)를 띄우고 `http://localhost:5173/places`에서:

- 카드 20개와 페이지 이동이 보인다
- 유형을 바꾸면 1페이지부터 시작하고, 마지막 페이지까지 넘긴 개수가 2절의 유형별 개수와 맞는다 (음식점 214곳 → 11페이지)
- 사진 있는 카드에 "사진: 한국관광공사", 없는 카드에 자리 표시 이미지
- 새로고침해도 유형 · 페이지가 유지된다
- 서버를 끈 채로 열면 오류 메시지가 보인다
