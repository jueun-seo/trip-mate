import { useState } from 'react'
import { Link } from 'react-router'
import { api } from '../api.js'
import { dateOfDay, dayCount } from '../routes/tripDates.js'

// 브라우저의 오늘 날짜를 "2026-12-01" 모양으로
function todayString() {
  const d = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

// 처음 골라 둘 일정: 종료일이 오늘 이후인 일정 중 가장 빠른 것. 없으면 목록의 마지막 일정.
// (trips는 서버가 시작일 순으로 준다)
function pickDefaultTrip(trips) {
  const today = todayString()
  return trips.find((t) => t.end_date >= today) ?? trips[trips.length - 1]
}

// 장소 상세에서 그 장소를 내 일정의 "며칠째"에 담는다. spec/addtotrip.md
// 버튼과 칸을 함께 그린다. 칸은 부모의 flex 줄 아래(전체 폭)로 펼쳐진다(w-100 + 부모의 flex-wrap).
export default function AddToTrip({ contentid }) {
  const [open, setOpen] = useState(false)
  const [trips, setTrips] = useState(null) // null이면 아직 불러오지 못했다
  const [loading, setLoading] = useState(false)
  const [loadError, setLoadError] = useState('')
  const [tripId, setTripId] = useState('')
  const [day, setDay] = useState(1)
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState(null) // { ok: boolean, text, tripId? }

  const trip = trips ? trips.find((t) => String(t.id) === tripId) : null
  const days = trip ? dayCount(trip.start_date, trip.end_date) : 0

  async function loadTrips() {
    setLoading(true)
    setLoadError('')
    try {
      const list = await api('/api/trips')
      setTrips(list)
      if (list.length > 0) {
        setTripId(String(pickDefaultTrip(list).id))
        setDay(1)
      }
    } catch (err) {
      setLoadError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function handleOpen() {
    if (open) {
      handleClose()
      return
    }
    setOpen(true)
    setMessage(null)
    // 칸을 처음 열 때(또는 지난번에 불러오지 못했을 때)만 일정을 불러온다
    if (trips === null && !loading) loadTrips()
  }

  function handleClose() {
    setOpen(false)
    setMessage(null)
  }

  function handleTripChange(e) {
    setTripId(e.target.value)
    setDay(1)
    setMessage(null)
  }

  function handleDayChange(e) {
    setDay(Number(e.target.value))
    setMessage(null)
  }

  async function handleAdd() {
    setMessage(null)
    setBusy(true)
    try {
      await api(`/api/trips/${trip.id}/places`, {
        method: 'POST',
        body: JSON.stringify({ contentid, day }),
      })
      setMessage({ ok: true, text: `「${trip.title}」 ${day}일째에 담았습니다.`, tripId: trip.id })
    } catch (err) {
      setMessage({ ok: false, text: err.message })
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <button
        type="button"
        className="btn btn-outline-primary btn-sm flex-shrink-0"
        aria-expanded={open}
        onClick={handleOpen}
      >
        <i className="bi bi-calendar-plus me-1"></i>일정에 담기
      </button>

      {open && (
        <div className="card card-body w-100">
          <div className="d-flex justify-content-between align-items-center mb-2">
            <h2 className="h6 mb-0">일정에 담기</h2>
            <button type="button" className="btn btn-outline-secondary btn-sm" onClick={handleClose}>
              닫기
            </button>
          </div>

          {loading && <p className="text-muted mb-0">불러오는 중...</p>}

          {!loading && loadError && (
            <div className="text-danger small" role="alert">
              {loadError}
            </div>
          )}

          {!loading && trips && trips.length === 0 && (
            <p className="mb-0">
              아직 일정이 없습니다.{' '}
              <Link to="/trips">일정 만들러 가기</Link>
            </p>
          )}

          {!loading && trips && trips.length > 0 && (
            <>
              <div className="row g-2">
                <div className="col-12">
                  <select
                    className="form-select form-select-sm"
                    aria-label="일정"
                    value={tripId}
                    onChange={handleTripChange}
                  >
                    {trips.map((t) => (
                      <option key={t.id} value={t.id}>
                        {t.title} ({t.start_date} ~ {t.end_date})
                      </option>
                    ))}
                  </select>
                </div>
                <div className="col">
                  <select
                    className="form-select form-select-sm"
                    aria-label="며칠째"
                    value={day}
                    onChange={handleDayChange}
                  >
                    {Array.from({ length: days }, (_, i) => i + 1).map((n) => (
                      <option key={n} value={n}>
                        {n}일째 ({dateOfDay(trip.start_date, n)})
                      </option>
                    ))}
                  </select>
                </div>
                <div className="col-auto">
                  <button
                    type="button"
                    className="btn btn-primary btn-sm"
                    disabled={busy}
                    onClick={handleAdd}
                  >
                    담기
                  </button>
                </div>
              </div>

              {message && (
                <div
                  className={`small mt-2 ${message.ok ? 'text-success' : 'text-danger'}`}
                  role={message.ok ? 'status' : 'alert'}
                >
                  {message.text}
                  {message.ok && (
                    <>
                      {' '}
                      <Link to={`/trips/${message.tripId}`}>일정 보기</Link>
                    </>
                  )}
                </div>
              )}
            </>
          )}
        </div>
      )}
    </>
  )
}
