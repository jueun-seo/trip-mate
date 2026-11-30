import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import { api } from '../api.js'
import { dayCount } from './tripDates.js'

const TITLE_MAX_LENGTH = 50

export default function TripList() {
  // 만들기에 성공할 때마다 version을 올려 목록을 다시 불러온다. 다시 불러오는 동안에도 이전 목록을 보인다.
  const [version, setVersion] = useState(0)
  const [result, setResult] = useState({ trips: null, error: '' })

  const [title, setTitle] = useState('')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [formError, setFormError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    let ignore = false
    api('/api/trips')
      .then((trips) => {
        if (!ignore) setResult({ trips, error: '' })
      })
      .catch((err) => {
        if (!ignore) setResult({ trips: null, error: err.message })
      })
    return () => {
      ignore = true
    }
  }, [version])

  async function handleSubmit(e) {
    e.preventDefault()
    setFormError('')
    setSubmitting(true)
    try {
      await api('/api/trips', {
        method: 'POST',
        body: JSON.stringify({ title, start_date: startDate, end_date: endDate }),
      })
      setTitle('')
      setStartDate('')
      setEndDate('')
      setVersion((v) => v + 1)
    } catch (err) {
      setFormError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  const { trips, error } = result
  const loading = trips === null && !error

  return (
    <div className="container py-4">
      <h1 className="h3 mb-3">일정</h1>

      <form className="card card-body mb-4" onSubmit={handleSubmit}>
        <h2 className="h6 mb-3">새 일정 만들기</h2>
        <div className="row g-2 align-items-end">
          <div className="col-md-5">
            <label className="form-label small mb-1" htmlFor="trip-title">
              제목
            </label>
            <input
              id="trip-title"
              type="text"
              className="form-control"
              maxLength={TITLE_MAX_LENGTH}
              value={title}
              onChange={(e) => setTitle(e.target.value)}
            />
          </div>
          <div className="col-md-3">
            <label className="form-label small mb-1" htmlFor="trip-start">
              시작일
            </label>
            <input
              id="trip-start"
              type="date"
              className="form-control"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
            />
          </div>
          <div className="col-md-3">
            <label className="form-label small mb-1" htmlFor="trip-end">
              종료일
            </label>
            <input
              id="trip-end"
              type="date"
              className="form-control"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
            />
          </div>
          <div className="col-md-1 d-grid">
            <button type="submit" className="btn btn-primary" disabled={submitting}>
              만들기
            </button>
          </div>
        </div>
        {formError && (
          <div className="text-danger small mt-2" role="alert">
            {formError}
          </div>
        )}
      </form>

      {loading && <p className="text-muted">불러오는 중...</p>}

      {error && (
        <div className="alert alert-danger" role="alert">
          {error}
        </div>
      )}

      {trips && trips.length === 0 && <p className="text-muted">아직 일정이 없습니다.</p>}

      {trips && trips.length > 0 && (
        <div className="list-group">
          {trips.map((trip) => (
            <Link
              key={trip.id}
              to={`/trips/${trip.id}`}
              className="list-group-item list-group-item-action d-flex justify-content-between align-items-center"
            >
              <div>
                <div className="fw-semibold">{trip.title}</div>
                <div className="small text-muted">
                  {trip.start_date} ~ {trip.end_date} ({dayCount(trip.start_date, trip.end_date)}일)
                </div>
              </div>
              <span className="badge text-bg-secondary">담은 장소 {trip.place_count}곳</span>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
