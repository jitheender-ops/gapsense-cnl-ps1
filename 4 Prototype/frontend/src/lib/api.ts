// Fetch wrapper: cookie session, CSRF header on unsafe methods, {"detail"} errors.
// The CSRF token lives in memory only (never storage); /api/me hands it back after a reload.

let csrfToken: string | null = null

export function setCsrfToken(token: string | null | undefined) {
  csrfToken = token ?? null
}

export class ApiError extends Error {
  readonly status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

type Detail = string | { msg?: string }[] | undefined

function messageOf(detail: Detail, status: number): string {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail.map((d) => d.msg ?? '').filter(Boolean).join('; ') || 'Invalid input'
  if (status === 0) return 'Cannot reach the GapSense server. Check that it is running.'
  return `Request failed with status ${status}`
}

export async function api<T>(
  path: string,
  init: { method?: 'GET' | 'POST' | 'PUT' | 'DELETE'; body?: unknown; signal?: AbortSignal } = {},
): Promise<T> {
  const method = init.method ?? 'GET'
  const headers: Record<string, string> = { Accept: 'application/json' }
  if (init.body !== undefined) headers['Content-Type'] = 'application/json'
  if (method !== 'GET' && !csrfToken && path !== '/login') {
    // Lost in memory (module reload): the session cookie can still recover it from /api/me.
    const me = await fetch('/api/me', { credentials: 'include', headers: { Accept: 'application/json' } })
    if (me.ok) csrfToken = ((await me.json()) as { csrf_token?: string }).csrf_token ?? null
  }
  if (method !== 'GET' && csrfToken) headers['X-CSRF-Token'] = csrfToken

  let res: Response
  try {
    res = await fetch(`/api${path}`, {
      method,
      headers,
      credentials: 'include',
      body: init.body === undefined ? undefined : JSON.stringify(init.body),
      signal: init.signal,
    })
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') throw err
    throw new ApiError(0, messageOf(undefined, 0))
  }
  if (res.status === 204) return undefined as T
  const data: unknown = await res.json().catch(() => null)
  if (!res.ok) {
    // A 5xx without a JSON body comes from the dev proxy or a gateway: the API itself is down.
    if (data === null && res.status >= 500) throw new ApiError(res.status, messageOf(undefined, 0))
    throw new ApiError(res.status, messageOf((data as { detail?: Detail } | null)?.detail, res.status))
  }
  return data as T
}

export const qs = (params: Record<string, string | number | undefined | null>) => {
  const p = new URLSearchParams()
  for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== null && v !== '') p.set(k, String(v))
  const s = p.toString()
  return s ? `?${s}` : ''
}

/** Lists may come back bare or wrapped ({items}, {results}, or a named key). */
export function asList<T>(data: unknown, key?: string): T[] {
  if (Array.isArray(data)) return data as T[]
  if (data && typeof data === 'object') {
    const o = data as Record<string, unknown>
    for (const k of [key, 'items', 'results', 'data'].filter(Boolean) as string[]) {
      if (Array.isArray(o[k])) return o[k] as T[]
    }
  }
  return []
}

/** A post-login target from router state, only if it is an in-app path: never "//host", "/\host" or a URL. */
export const safePath = (path: string | undefined | null): string | null =>
  typeof path === 'string' && /^\/(?![/\\])[^\s\\]*$/.test(path) && path !== '/login' ? path : null
