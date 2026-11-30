// 일정 날짜 계산. "2026-12-01" 같은 날짜 문자열만 다룬다.
// 시간대 때문에 하루가 밀리지 않도록 UTC 기준으로 계산한다.

const DAY_MS = 24 * 60 * 60 * 1000

function toUtc(iso) {
  const [y, m, d] = iso.split('-').map(Number)
  return Date.UTC(y, m - 1, d)
}

// 시작일 ~ 종료일의 일수 (시작일과 종료일이 같으면 1일)
export function dayCount(start, end) {
  return Math.round((toUtc(end) - toUtc(start)) / DAY_MS) + 1
}

// 시작일 기준 N일째의 날짜 (1일째 = 시작일)
export function dateOfDay(start, n) {
  return new Date(toUtc(start) + (n - 1) * DAY_MS).toISOString().slice(0, 10)
}
