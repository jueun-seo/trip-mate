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

export async function chatStream(messages) {
  const res = await fetch(BASE_URL + '/api/chat', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({messages: messages})
  })
  const text = res.text()
  return text
}

const parts= ArrayBuffer.split('\n\n')
buffer = parts.pop()

for (const part of parts) {
  if (part.startsWith("data: ")) {
    const data = JSON.parse(part.slice(6))
    if (data.text) {
      console.log(data.text)
    }
  }
}