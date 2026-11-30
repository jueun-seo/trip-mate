const BASE_URL = 'http://localhost:8000'

export async function api(path, options = {}) {
  const res = await fetch(BASE_URL + path, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...options.headers },
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || '요청에 실패했습니다.')
  }
  return res.status === 204 ? null : res.json()
}
