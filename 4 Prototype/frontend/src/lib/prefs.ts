import { useSyncExternalStore } from 'react'
import type { Lang } from './types'

// Theme and reason-text language: device preferences, kept in localStorage.

type Theme = 'light' | 'dark'
type Prefs = { theme: Theme; lang: Lang }

const KEY = 'gapsense.prefs.v1'
const listeners = new Set<() => void>()

function load(): Prefs {
  const dark = window.matchMedia?.('(prefers-color-scheme: dark)').matches
  const fallback: Prefs = { theme: dark ? 'dark' : 'light', lang: 'en' }
  try {
    const raw = JSON.parse(localStorage.getItem(KEY) ?? 'null') as Partial<Prefs> | null
    return {
      theme: raw?.theme === 'dark' || raw?.theme === 'light' ? raw.theme : fallback.theme,
      lang: raw?.lang === 'hi' || raw?.lang === 'te' ? raw.lang : 'en',
    }
  } catch {
    return fallback
  }
}

let state = load()

function apply() {
  document.documentElement.classList.toggle('dark', state.theme === 'dark')
  document.documentElement.lang = state.lang
}
apply()

export function setPrefs(patch: Partial<Prefs>) {
  state = { ...state, ...patch }
  try {
    localStorage.setItem(KEY, JSON.stringify(state))
  } catch {
    /* private mode: preference lasts for the session */
  }
  apply()
  listeners.forEach((l) => l())
}

const subscribe = (l: () => void) => {
  listeners.add(l)
  return () => listeners.delete(l)
}

export const usePrefs = () => useSyncExternalStore(subscribe, () => state)

export const LANGS: { id: Lang; label: string; name: string }[] = [
  { id: 'en', label: 'EN', name: 'English' },
  { id: 'hi', label: 'हिं', name: 'हिन्दी (Hindi)' },
  { id: 'te', label: 'తె', name: 'తెలుగు (Telugu)' },
]
