import { useEffect, useState } from 'react'
import { api } from '../api.js'

// 장소 상세의 하트 버튼. 찜 여부는 서버가 정하고, 화면은 서버가 돌려준 favorited로 하트를 그린다.
// - 처음 열 때 GET으로 찜 상태를 가져온다. 그동안(과 가져오지 못했을 때)은 눌리지 않는다.
// - 누르면 지금 하트 모양에 따라 PUT(빈 하트) 또는 DELETE(채워진 하트)를 보내고, 응답의 favorited로 다시 그린다.
//   다른 탭에서 상태가 바뀌어 화면이 옛 상태여도 누른 대로 목표 상태로 맞춰진다.
// - 요청 중에는 하트 모양은 그대로 두고 버튼만 막는다(빠르게 두 번 눌러도 꼬이지 않게).
export default function FavoriteButton({ contentid }) {
  // 응답을 어떤 장소(key)의 것인지와 함께 담아 둔다. 지금 장소의 응답이 아직 없으면 "불러오는 중"이다.
  const [state, setState] = useState({ key: '', ready: false, favorited: false, error: '' })
  const [busy, setBusy] = useState(false)

  const loading = state.key !== contentid
  const ready = !loading && state.ready // 찜 상태를 가져왔을 때만 누를 수 있다
  const favorited = !loading && state.favorited
  const error = loading ? '' : state.error
  const path = `/api/favorites/${encodeURIComponent(contentid)}`

  useEffect(() => {
    let ignore = false
    api(path)
      .then((res) => {
        if (!ignore) setState({ key: contentid, ready: true, favorited: res.favorited, error: '' })
      })
      .catch((err) => {
        if (!ignore) setState({ key: contentid, ready: false, favorited: false, error: err.message })
      })
    return () => {
      ignore = true
    }
  }, [contentid, path])

  async function handleClick() {
    setBusy(true)
    try {
      const res = await api(path, { method: favorited ? 'DELETE' : 'PUT' })
      setState({ key: contentid, ready: true, favorited: res.favorited, error: '' })
    } catch (err) {
      // 실패하면 하트 모양은 바뀌지 않고 오류만 보인다
      setState((prev) => ({ ...prev, error: err.message }))
    } finally {
      setBusy(false)
    }
  }

  return (
    <span className="d-inline-flex align-items-center flex-shrink-0">
      <button
        type="button"
        className={`btn btn-link p-0 border-0 fs-3 lh-1 ${favorited ? 'text-danger' : 'text-secondary'}`}
        aria-label={favorited ? '찜 취소' : '찜하기'}
        aria-pressed={favorited}
        disabled={!ready || busy}
        onClick={handleClick}
      >
        <i className={`bi ${favorited ? 'bi-heart-fill' : 'bi-heart'}`}></i>
      </button>
      {error && (
        <span className="text-danger small ms-2" role="alert">
          {error}
        </span>
      )}
    </span>
  )
}
