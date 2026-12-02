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

export async function chatStream(messages, onText) {
  const res = await fetch(BASE_URL + '/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ messages: messages }),
  })

  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const parts = buffer.split('\n\n')
    buffer = parts.pop()

    for (const part of parts) {
      if (part.startsWith('data: ')) {
        const data = JSON.parse(part.slice(6))
        if (data.text) onText(data.text)
      }
    }
  }
}
