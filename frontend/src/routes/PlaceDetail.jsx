import { useEffect, useState } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router'
import { api } from '../api.js'
import AddToTrip from '../components/AddToTrip.jsx'
import FavoriteButton from '../components/FavoriteButton.jsx'
import PlacePhoto from '../components/PlacePhoto.jsx'
import { TYPE_NAMES } from './placeTypes.js'
import AskPlace from '../components/AskPlace.jsx'

const OVERVIEW_LIMIT = 500

// modifiedtime("20261120154143")의 앞 8자리를 "2026-11-20"으로. 형식이 다르면 보이지 않는다.
function formatDate(modifiedtime) {
  const m = /^(\d{4})(\d{2})(\d{2})/.exec(modifiedtime || '')
  return m ? `${m[1]}-${m[2]}-${m[3]}` : ''
}

// 설명. 줄바꿈은 살리고(pre-line) HTML로 해석하지 않는다(React가 글자 그대로 그린다).
// 500자를 넘으면 500자까지만 보이고 "더 보기"로 전부 펼친다.
function Overview({ text }) {
  const [expanded, setExpanded] = useState(false)
  const chars = [...text] // 글자 단위로 센다(이모지 같은 두 칸짜리 글자가 중간에 잘리지 않게)
  const long = chars.length > OVERVIEW_LIMIT
  const shown = long && !expanded ? chars.slice(0, OVERVIEW_LIMIT).join('') + '…' : text

  return (
    <>
      <p style={{ whiteSpace: 'pre-line' }}>{shown}</p>
      {long && !expanded && (
        <button type="button" className="btn btn-link p-0" onClick={() => setExpanded(true)}>
          더 보기
        </button>
      )}
    </>
  )
}

export default function PlaceDetail() {
  const { contentid } = useParams()
  const navigate = useNavigate()
  const location = useLocation()

  // 응답을 어떤 요청(contentid)의 것인지와 함께 담아 둔다. 응답이 아직 없으면 "불러오는 중"이다.
  const [result, setResult] = useState({ key: '', data: null, error: '' })
  const loading = result.key !== contentid
  const place = loading ? null : result.data
  const error = loading ? '' : result.error

  useEffect(() => {
    let ignore = false
    api(`/api/places/${encodeURIComponent(contentid)}`)
      .then((res) => {
        if (!ignore) setResult({ key: contentid, data: res, error: '' })
      })
      .catch((err) => {
        if (!ignore) setResult({ key: contentid, data: null, error: err.message })
      })
    return () => {
      ignore = true
    }
  }, [contentid])

  // 앱 안에서 넘어왔으면 뒤로 가기(목록의 유형 · 검색어 · 페이지가 주소창 쿼리라 그대로 돌아온다).
  // 주소를 직접 열었거나 북마크로 열었으면(location.key === 'default') 앱 밖으로 나가지 않게 /places로 간다.
  function goBack() {
    if (location.key !== 'default') navigate(-1)
    else navigate('/places')
  }

  const date = place ? formatDate(place.modifiedtime) : ''

  return (
    <div className="container py-4">
      <button type="button" className="btn btn-outline-secondary btn-sm mb-3" onClick={goBack}>
        <i className="bi bi-arrow-left me-1"></i>뒤로
      </button>

      {loading && <p className="text-muted">불러오는 중...</p>}

      {!loading && error && (
        <div className="alert alert-danger" role="alert">
          <p className="mb-2">{error}</p>
          <Link to="/places" className="alert-link">
            목록으로 가기
          </Link>
        </div>
      )}

      {!loading && !error && place && (
        <>
          <div className="row g-4 mb-3">
            <div className="col-md-6">
              <PlacePhoto
                src={place.firstimage}
                alt={place.title}
                height={320}
                className="rounded"
              />
            </div>
            <div className="col-md-6">
              <span className="badge text-bg-secondary mb-2">
                {TYPE_NAMES[place.contenttypeid] || '기타'}
              </span>
              {/* flex-wrap: 일정에 담기 칸은 w-100이라 제목 줄 아래 새 줄로 펼쳐진다 */}
              <div className="d-flex flex-wrap align-items-start gap-2">
                <h1 className="h3" style={{ flex: '1 1 10rem' }}>
                  {place.title}
                </h1>
                {/* 다른 장소로 넘어가면 이전 장소의 하트 · 담기 칸 상태가 남지 않도록 key를 준다 */}
                <FavoriteButton key={place.contentid} contentid={place.contentid} />
                <AddToTrip key={`trip-${place.contentid}`} contentid={place.contentid} />
              </div>
              {place.addr1 && <p className="text-muted mb-1">{place.addr1}</p>}
              {date && <p className="small text-muted mb-0">최종 수정일: {date}</p>}
            </div>
          </div>

          {/* 다른 장소로 넘어가면 "더 보기" 상태가 접힌 채로 돌아가도록 key를 준다 */}
          <Overview key={place.contentid} text={place.overview} />

          {/* 다른 장소로 넘어가면 이전 질문 · 답이 남지 않도록 key를 준다 */}
          <AskPlace key={`ask-${place.contentid}`} contentid={place.contentid} />
        </>
      )}
    </div>
  )
}
