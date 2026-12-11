import { lazy, Suspense, useEffect, useState } from 'react'
import { NavLink, Outlet } from 'react-router'
import { Building2, FlaskConical, FolderKanban, Inbox, Landmark, LayoutDashboard, LogOut, Moon, PencilRuler, Search, Sun, type LucideIcon } from '@/lib/icons'
import { Button } from '@/components/ui/button'
import { Mark } from '@/components/Signature'
import { SyntheticBanner } from '@/components/Prov'
import { LANGS, setPrefs, usePrefs } from '@/lib/prefs'
import { prefetchRoutes } from '@/lib/routes'
import { NAV, ROLE_LABEL, useLogout } from '@/lib/session'
import type { Me } from '@/lib/types'
import { cn } from '@/lib/utils'
import { SectionNav } from '@/components/SectionNav'

const CommandPalette = lazy(() => import('./CommandPalette').then((m) => ({ default: m.CommandPalette })))

const ICONS: Record<string, LucideIcon> = {
  '/today': Inbox,
  '/dashboard': LayoutDashboard,
  '/evidence': FlaskConical,
  '/finance': Landmark,
  '/build': PencilRuler,
  '/projects': FolderKanban,
  '/accounts': Building2,
}

const isMac = typeof navigator !== 'undefined' && /Mac|iPhone|iPad/.test(navigator.platform)

export function LangToggle({ className }: { className?: string }) {
  const { lang } = usePrefs()
  return (
    <div role="radiogroup" aria-label="Reason text language" className={cn('inline-flex rounded-md border bg-card p-0.5', className)}>
      {LANGS.map((l) => (
        <button
          key={l.id}
          role="radio"
          aria-checked={lang === l.id}
          aria-label={l.name}
          onClick={() => setPrefs({ lang: l.id })}
          className={cn(
            'min-w-9 rounded px-2 py-1 text-xs font-medium transition-colors',
            lang === l.id ? 'bg-primary text-primary-foreground' : 'text-muted-foreground hover:text-foreground',
          )}
        >
          {l.label}
        </button>
      ))}
    </div>
  )
}

function ThemeToggle() {
  const { theme } = usePrefs()
  const dark = theme === 'dark'
  return (
    <Button
      variant="ghost"
      size="icon"
      aria-label={dark ? 'Switch to light theme' : 'Switch to dark theme'}
      onClick={() => setPrefs({ theme: dark ? 'light' : 'dark' })}
    >
      {dark ? <Sun aria-hidden /> : <Moon aria-hidden />}
    </Button>
  )
}

export function AppShell({ me }: { me: Me }) {
  const [paletteOpen, setPaletteOpen] = useState(false)
  const [paletteLoaded, setPaletteLoaded] = useState(false)
  const logout = useLogout()
  const items = NAV.filter((n) => n.roles.includes(me.role))
  // Reason-text language is for people who read cards in the field. The head and finance screens show
  // English reasons only, so a language switch there would just add a false "translation pending" note.
  const showLang = me.role !== 'sales_head' && me.role !== 'finance'
  const { lang } = usePrefs()

  useEffect(() => {
    if (!showLang && lang !== 'en') setPrefs({ lang: 'en' })
  }, [showLang, lang])

  // Warm this role's other screens once the current one has rendered.
  useEffect(() => prefetchRoutes(NAV.filter((n) => n.roles.includes(me.role)).map((n) => n.to)), [me.role])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        setPaletteLoaded(true)
        setPaletteOpen((o) => !o)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  const openPalette = () => {
    setPaletteLoaded(true)
    setPaletteOpen(true)
  }

  return (
    <div className="min-h-dvh lg:grid lg:grid-cols-[232px_1fr]">
      <a href="#main" className="sr-only z-50 rounded bg-primary px-3 py-2 text-primary-foreground focus:not-sr-only focus:fixed focus:top-2 focus:left-2">
        Skip to content
      </a>

      {/* Desktop sidebar */}
      <aside className="sticky top-0 hidden h-dvh flex-col bg-nav text-nav-foreground lg:flex" aria-label="Main">
        <div className="flex items-center gap-2.5 px-5 pt-6 pb-8">
          <Mark />
          <span className="text-[17px] font-semibold tracking-tight text-nav-active">GapSense</span>
        </div>
        <nav className="flex flex-1 flex-col gap-0.5 px-3">
          {items.map((n) => {
            const Icon = ICONS[n.to]
            return (
              <NavLink
                key={n.to}
                to={n.to}
                className={({ isActive }) =>
                  cn(
                    'flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors hover:bg-white/5 hover:text-nav-active',
                    isActive && 'bg-white/10 font-medium text-nav-active',
                  )
                }
              >
                <Icon className="size-4" aria-hidden />
                {n.label}
              </NavLink>
            )
          })}
        </nav>
        <div className="border-t border-white/10 p-4">
          <p className="truncate text-sm font-medium text-nav-active">{me.name}</p>
          <p className="text-xs">{ROLE_LABEL[me.role]}</p>
          <button
            onClick={() => logout.mutate()}
            className="mt-3 flex items-center gap-2 rounded text-xs hover:text-nav-active"
          >
            <LogOut className="size-3.5" aria-hidden /> Sign out
          </button>
        </div>
      </aside>

      <div className="flex min-w-0 flex-col">
        {/* Banner and header stick together: the synthetic-data notice never scrolls away. */}
        <div className="sticky top-0 z-30">
        <SyntheticBanner />
        <header className="flex h-14 items-center gap-2 border-b bg-background/90 px-4 backdrop-blur supports-[backdrop-filter]:bg-background/75 sm:px-6">
          <div className="flex items-center gap-2 lg:hidden">
            <Mark />
            <span className="font-semibold tracking-tight">GapSense</span>
          </div>
          <button
            onClick={openPalette}
            className="ml-auto flex h-9 items-center gap-2 rounded-md border bg-card px-3 text-sm text-muted-foreground hover:text-foreground lg:ml-0 lg:w-80"
            aria-label="Open search and command palette"
          >
            <Search className="size-4" aria-hidden />
            <span className="hidden sm:inline">Jump to account or screen</span>
            <kbd className="ml-auto hidden rounded border bg-muted px-1.5 text-[11px] sm:inline">{isMac ? '⌘' : 'Ctrl'} K</kbd>
          </button>
          <div className="flex items-center gap-1 lg:ml-auto">
            {showLang ? <LangToggle className="hidden sm:inline-flex" /> : null}
            <ThemeToggle />
            <Button variant="ghost" size="icon" className="lg:hidden" aria-label="Sign out" onClick={() => logout.mutate()}>
              <LogOut aria-hidden />
            </Button>
          </div>
        </header>
        <SectionNav />
        </div>

        <main id="main" className="mx-auto w-full max-w-[1400px] flex-1 px-4 pt-6 pb-28 sm:px-6 lg:pb-10">
          <Outlet />
        </main>
      </div>

      {/* Phone tab bar: sellers work from their phones */}
      <nav
        aria-label="Main"
        className="fixed inset-x-0 bottom-0 z-40 grid border-t bg-card/95 pb-[env(safe-area-inset-bottom)] backdrop-blur lg:hidden"
        style={{ gridTemplateColumns: `repeat(${items.length}, minmax(0, 1fr))` }}
      >
        {items.map((n) => {
          const Icon = ICONS[n.to]
          return (
            <NavLink
              key={n.to}
              to={n.to}
              className={({ isActive }) =>
                cn('flex min-h-14 flex-col items-center justify-center gap-0.5 text-[11px]', isActive ? 'font-medium text-primary' : 'text-muted-foreground')
              }
            >
              <Icon className="size-5" aria-hidden />
              {n.label}
            </NavLink>
          )
        })}
      </nav>

      {paletteLoaded ? (
        <Suspense fallback={null}>
          <CommandPalette me={me} open={paletteOpen} onOpenChange={setPaletteOpen} />
        </Suspense>
      ) : null}
    </div>
  )
}
