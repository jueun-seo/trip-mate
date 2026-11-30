import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import { api } from '../api.js'
import { TYPE_NAMES } from './placeTypes.js'
import { dateOfDay, dayCount } from './tripDates.js'

const TITLE_MAX_LENGTH = 50
const Q_MAX_LENGTH = 50
const RESULT_SIZE = 10

// 장소 담기 칸: 며칠째를 고르고, 검색해서, 결과에서 "담기"를 누른다.
function AddPlacePanel({ trip, days, onChanged }) {
  const [selectedDay, setSelectedDay] = useState(1)
  const [input, setInput] = useState('')
  const [results, setResults] = useState(null) // null이면 안내 문구만 보인다
  const [message, setMessage] = useState('') // 검색 · 담기 오류(서버 detail)
  const requestId = useRef(0)

  // 기간을 줄여 고른 날이 범위를 넘으면 마지막 날로 맞춘다
  const day = Math.min(selectedDay, days)

  function handleInput(value) {
    setInput(value)
    if (!value.trim()) {
      // 검색어를 지우면 안내로 돌아간다. 늦게 도착하는 이전 검색 결과는 버린다.
      requestId.current += 1
      setResults(null)
      setMessage('')
    }
  }

  async function handleSearch(e) {
    e.preventDefault()
    const q = input.trim()
    if (!q) {
      setResults(null)
      return
    }
    const mine = ++requestId.current
    setMessage('')
    try {
      const res = await api(`/api/places?q=${encodeURIComponent(q)}&size=${RESULT_SIZE}`)
      if (mine === requestId.current) setResults(res)
    } catch (err) {
      if (mine === requestId.current) {
        setResults(null)
        setMessage(err.message)
      }
    }
  }

  async function handleAdd(place) {
    setMessage('')
    try {
      await api(`/api/trips/${trip.id}/places`, {
        method: 'POST',
        body: JSON.stringify({ contentid: place.contentid, day }),
      })
      await onChanged()
    } catch (err) {
      setMessage(err.message)
    }
  }

  return (
    <section className="card card-body mt-4">
      <h2 className="h5 mb-3">장소 담기</h2>

      <form className="row g-2 mb-3" onSubmit={handleSearch}>
        <div className="col-auto">
          <select
            className="form-select"
            aria-label="며칠째"
            value={day}
            onChange={(e) => setSelectedDay(Number(e.target.value))}
          >
            {Array.from({ length: days }, (_, i) => i + 1).map((n) => (
              <option key={n} value={n}>
                {n}일째
              </option>
            ))}
          </select>
        </div>
        <div className="col">
          <input
            type="text"
            className="form-control"
            placeholder="장소 이름으로 검색"
            aria-label="장소 이름 검색"
            maxLength={Q_MAX_LENGTH}
            value={input}
            onChange={(e) => handleInput(e.target.value)}
          />
        </div>
        <div className="col-auto">
          <button type="submit" className="btn btn-primary">
            <i className="bi bi-search me-1"></i>검색
          </button>
        </div>
      </form>

      {message && (
        <div className="text-danger small mb-2" role="alert">
          {message}
        </div>
      )}

      {results === null && <p className="text-muted mb-0">장소 이름을 검색해 보세요.</p>}

      {results && results.items.length === 0 && (
        <p className="text-muted mb-0">조건에 맞는 장소가 없습니다.</p>
      )}

      {results && results.items.length > 0 && (
        <>
          <ul className="list-group">
            {results.items.map((place) => (
              <li
                key={place.contentid}
                className="list-group-item d-flex justify-content-between align-items-center gap-2"
              >
                <div>
                  <span className="badge text-bg-secondary me-2">
                    {TYPE_NAMES[place.contenttypeid] || '기타'}
                  </span>
                  <span className="fw-semibold">{place.title}</span>
                  {place.addr1 && <div className="small text-muted">{place.addr1}</div>}
                </div>
                <button
                  type="button"
                  className="btn btn-outline-primary btn-sm flex-shrink-0"
                  onClick={() => handleAdd(place)}
                >
                  {day}일째에 담기
                </button>
              </li>
            ))}
          </ul>
          {results.total > results.items.length && (
            <p className="small text-muted mt-2 mb-0">
              검색 결과 {results.total}곳 중 {results.items.length}곳만 보입니다. 검색어를 좁혀 보세요.
            </p>
          )}
        </>
      )}
    </section>
  )
}

// 일정 하나: 제목 · 기간 · 고치기 · 지우기 · 날마다 담긴 장소 · 장소 담기
function TripView({ trip, onUpdate, onChanged }) {
  const navigate = useNavigate()
  const days = dayCount(trip.start_date, trip.end_date)

  const [editing, setEditing] = useState(false)
  const [title, setTitle] = useState('')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [editError, setEditError] = useState('')
  const [actionError, setActionError] = useState('') // 지우기 · 빼기 오류

  function startEdit() {
    setTitle(trip.title)
    setStartDate(trip.start_date)
    setEndDate(trip.end_date)
    setEditError('')
    setEditing(true)
  }

  async function handleSave(e) {
    e.preventDefault()
    setEditError('')
    try {
      const updated = await api(`/api/trips/${trip.id}`, {
        method: 'PUT',
        body: JSON.stringify({ title, start_date: startDate, end_date: endDate }),
      })
      onUpdate(updated)
      setEditing(false)
    } catch (err) {
      setEditError(err.message)
    }
  }

  async function handleDelete() {
    const count = trip.places.length
    const what = count > 0 ? `"${trip.title}" 일정과 담은 장소 ${count}곳을` : `"${trip.title}" 일정을`
    if (!window.confirm(`${what} 지울까요?`)) return
    setActionError('')
    try {
      await api(`/api/trips/${trip.id}`, { method: 'DELETE' })
      navigate('/trips')
    } catch (err) {
      setActionError(err.message)
    }
  }

  async function handleRemove(item) {
    setActionError('')
    try {
      await api(`/api/trips/${trip.id}/places/${item.id}`, { method: 'DELETE' })
      await onChanged()
    } catch (err) {
      setActionError(err.message)
    }
  }

  return (
    <>
      {!editing && (
        <div className="d-flex justify-content-between align-items-start flex-wrap gap-2 mb-3">
          <div>
            <h1 className="h3 mb-1">{trip.title}</h1>
            <p className="text-muted mb-0">
              {trip.start_date} ~ {trip.end_date} ({days}일)
            </p>
          </div>
          <div className="d-flex gap-2">
            <button type="button" className="btn btn-outline-secondary btn-sm" onClick={startEdit}>
              고치기
            </button>
            <button type="button" className="btn btn-outline-danger btn-sm" onClick={handleDelete}>
              지우기
            </button>
          </div>
        </div>
      )}

      {editing && (
        <form className="card card-body mb-3" onSubmit={handleSave}>
          <div className="row g-2 align-items-end">
            <div className="col-md-5">
              <label className="form-label small mb-1" htmlFor="edit-title">
                제목
              </label>
              <input
                id="edit-title"
                type="text"
                className="form-control"
                maxLength={TITLE_MAX_LENGTH}
                value={title}
                onChange={(e) => setTitle(e.target.value)}
              />
            </div>
            <div className="col-md-3">
              <label className="form-label small mb-1" htmlFor="edit-start">
                시작일
              </label>
              <input
                id="edit-start"
                type="date"
                className="form-control"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
              />
            </div>
            <div className="col-md-3">
              <label className="form-label small mb-1" htmlFor="edit-end">
                종료일
              </label>
              <input
                id="edit-end"
                type="date"
                className="form-control"
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
              />
            </div>
          </div>
          <div className="d-flex gap-2 mt-3">
            <button type="submit" className="btn btn-primary btn-sm">
              저장
            </button>
            <button
              type="button"
              className="btn btn-outline-secondary btn-sm"
              onClick={() => setEditing(false)}
            >
              취소
            </button>
          </div>
          {editError && (
            <div className="text-danger small mt-2" role="alert">
              {editError}
            </div>
          )}
        </form>
      )}

      {actionError && (
        <div className="alert alert-danger" role="alert">
          {actionError}
        </div>
      )}

      {Array.from({ length: days }, (_, i) => i + 1).map((n) => {
        const items = trip.places.filter((item) => item.day === n)
        return (
          <section key={n} className="mb-3">
            <h2 className="h6 border-bottom pb-1">
              {n}일째 ({dateOfDay(trip.start_date, n)})
            </h2>
            {items.length === 0 ? (
              <p className="text-muted small mb-0">담은 장소가 없습니다.</p>
            ) : (
              <ul className="list-group">
                {items.map((item) => (
                  <li
                    key={item.id}
                    className="list-group-item d-flex justify-content-between align-items-center gap-2"
                  >
                    <div>
                      <span className="badge text-bg-secondary me-2">
                        {TYPE_NAMES[item.place.contenttypeid] || '기타'}
                      </span>
                      <Link to={`/places/${item.place.contentid}`}>{item.place.title}</Link>
                    </div>
                    <button
                      type="button"
                      className="btn btn-outline-secondary btn-sm flex-shrink-0"
                      onClick={() => handleRemove(item)}
                    >
                      빼기
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </section>
        )
      })}

      <AddPlacePanel trip={trip} days={days} onChanged={onChanged} />
    </>
  )
}

export default function TripDetail() {
  const { id } = useParams()

  // 응답을 어떤 요청(id)의 것인지와 함께 담아 둔다. 응답이 아직 없으면 "불러오는 중"이다.
  // 수정 · 담기 · 빼기 뒤에는 같은 id의 데이터만 갈아 끼우므로 화면이 깜빡이지 않는다.
  const [result, setResult] = useState({ key: '', trip: null, error: '' })
  const loading = result.key !== id
  const trip = loading ? null : result.trip
  const error = loading ? '' : result.error

  useEffect(() => {
    let ignore = false
    api(`/api/trips/${encodeURIComponent(id)}`)
      .then((res) => {
        if (!ignore) setResult({ key: id, trip: res, error: '' })
      })
      .catch((err) => {
        if (!ignore) setResult({ key: id, trip: null, error: err.message })
      })
    return () => {
      ignore = true
    }
  }, [id])

  function handleUpdate(updated) {
    setResult({ key: id, trip: updated, error: '' })
  }

  async function handleChanged() {
    const fresh = await api(`/api/trips/${encodeURIComponent(id)}`)
    setResult({ key: id, trip: fresh, error: '' })
  }

  return (
    <div className="container py-4">
      <Link to="/trips" className="btn btn-outline-secondary btn-sm mb-3">
        <i className="bi bi-arrow-left me-1"></i>일정 목록
      </Link>

      {loading && <p className="text-muted">불러오는 중...</p>}

      {!loading && error && (
        <div className="alert alert-danger" role="alert">
          <p className="mb-2">{error}</p>
          <Link to="/trips" className="alert-link">
            일정 목록으로 가기
          </Link>
        </div>
      )}

      {!loading && !error && trip && (
        // 다른 일정으로 넘어가면 고치기 · 검색 상태가 초기화되도록 key를 준다
        <TripView key={trip.id} trip={trip} onUpdate={handleUpdate} onChanged={handleChanged} />
      )}
    </div>
  )
}
