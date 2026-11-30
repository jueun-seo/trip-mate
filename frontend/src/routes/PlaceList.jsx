import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router'
import { api } from '../api.js'

const SIZE = 20
const MAX_PAGE = 1_000_000

const TYPE_NAMES = {
  12: '관광지',
  14: '문화시설',
  15: '축제',
  25: '여행코스',
  28: '레포츠',
  32: '숙박',
  38: '쇼핑',
  39: '음식점',
}

export default function PlaceList() {
  const [searchParams, setSearchParams] = useSearchParams()
  const contenttypeid = searchParams.get('contenttypeid') || ''
  // 주소창 값은 믿지 않는다: 정수가 아니거나 1 미만이면 1, 상한(1,000,000)을 넘으면 상한
  const rawPage = Math.floor(Number(searchParams.get('page')))
  const page = rawPage >= 1 ? Math.min(rawPage, MAX_PAGE) : 1

  // 응답을 어떤 요청(key)의 것인지와 함께 담아 둔다.
  // 지금 요청의 응답이 아직 없으면 "불러오는 중"이다.
  const [result, setResult] = useState({ key: '', data: null, error: '' })
  const key = `${contenttypeid}|${page}`
  const loading = result.key !== key
  const data = loading ? null : result.data
  const error = loading ? '' : result.error

  useEffect(() => {
    let ignore = false
    const params = new URLSearchParams({ page, size: SIZE })
    if (contenttypeid) params.set('contenttypeid', contenttypeid)

    api(`/api/places?${params}`)
      .then((res) => {
        if (!ignore) setResult({ key, data: res, error: '' })
      })
      .catch((err) => {
        if (!ignore) setResult({ key, data: null, error: err.message })
      })
    return () => {
      ignore = true
    }
  }, [key, contenttypeid, page])

  function changeType(id) {
    // 유형을 바꾸면 1페이지로 돌아간다
    setSearchParams(id ? { contenttypeid: id } : {})
    window.scrollTo(0, 0)
  }

  function changePage(next) {
    const params = {}
    if (contenttypeid) params.contenttypeid = contenttypeid
    params.page = next
    setSearchParams(params)
    window.scrollTo(0, 0)
  }

  const totalPages = data ? Math.max(1, Math.ceil(data.total / SIZE)) : 1

  return (
    <div className="container py-4">
      <h1 className="h3 mb-3">경주 장소</h1>

      <div className="d-flex flex-wrap gap-2 mb-4">
        <button
          type="button"
          className={`btn btn-sm ${contenttypeid ? 'btn-outline-primary' : 'btn-primary'}`}
          onClick={() => changeType('')}
        >
          전체
        </button>
        {Object.entries(TYPE_NAMES).map(([id, name]) => (
          <button
            key={id}
            type="button"
            className={`btn btn-sm ${contenttypeid === id ? 'btn-primary' : 'btn-outline-primary'}`}
            onClick={() => changeType(id)}
          >
            {name}
          </button>
        ))}
      </div>

      {loading && <p className="text-muted">불러오는 중...</p>}

      {!loading && error && (
        <div className="alert alert-danger" role="alert">
          {error}
        </div>
      )}

      {!loading && !error && data && data.items.length === 0 && (
        <p className="text-muted">조건에 맞는 장소가 없습니다.</p>
      )}

      {!loading && !error && data && data.items.length > 0 && (
        <div className="row row-cols-1 row-cols-sm-2 row-cols-lg-4 g-3">
            {data.items.map((place) => (
              <div className="col" key={place.contentid}>
                <div className="card h-100">
                  {place.firstimage ? (
                    <img
                      src={place.firstimage}
                      alt={place.title}
                      className="card-img-top"
                      style={{ height: 160, objectFit: 'cover' }}
                    />
                  ) : (
                    <div
                      className="card-img-top d-flex align-items-center justify-content-center bg-light text-secondary"
                      style={{ height: 160 }}
                    >
                      <i className="bi bi-image fs-1"></i>
                    </div>
                  )}
                  <div className="card-body">
                    <span className="badge text-bg-secondary mb-2">
                      {TYPE_NAMES[place.contenttypeid] || '기타'}
                    </span>
                    <h2 className="h6 card-title">{place.title}</h2>
                    <p className="card-text small text-muted mb-0">{place.addr1}</p>
                  </div>
                  {place.firstimage && (
                    <div className="card-footer small text-muted">사진: 한국관광공사</div>
                  )}
                </div>
              </div>
            ))}
        </div>
      )}

      {/* 마지막 페이지를 넘은 page로 열어도(items 비어 있어도) 이동 버튼은 보인다 */}
      {!loading && !error && data && data.total > 0 && (
        <div className="d-flex justify-content-center align-items-center gap-3 mt-4">
          <button
            type="button"
            className="btn btn-outline-secondary btn-sm"
            disabled={page <= 1}
            onClick={() => changePage(Math.min(page - 1, totalPages))}
          >
            이전
          </button>
          <span>
            {page} / {totalPages}
          </span>
          <button
            type="button"
            className="btn btn-outline-secondary btn-sm"
            disabled={page >= totalPages}
            onClick={() => changePage(page + 1)}
          >
            다음
          </button>
        </div>
      )}
    </div>
  )
}
