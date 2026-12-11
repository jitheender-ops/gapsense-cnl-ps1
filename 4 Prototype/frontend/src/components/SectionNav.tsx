import { useEffect, useRef, useState } from 'react'
import { useLocation } from 'react-router'
import { cn } from '@/lib/utils'

type Item = { id: string; label: string }
const OFFSET = 180 // sticky banner + header + this bar, plus a little air

/** A sticky row of the page's sections (any element with data-nav and an id), so a long screen is one tap from any part. */
export function SectionNav() {
  const { pathname } = useLocation()
  const [items, setItems] = useState<Item[]>([])
  const [active, setActive] = useState<string | null>(null)
  const row = useRef<HTMLOListElement>(null)
  const picked = useRef<string | null>(null) // a tapped chip stays lit even when the page end stops its section short of the top

  // Sections appear as their data loads, so keep reading the page until it settles.
  useEffect(() => {
    const main = document.getElementById('main')
    if (!main) return
    const read = () => {
      const next = [...main.querySelectorAll<HTMLElement>('[data-nav][id]')].map((el) => ({ id: el.id, label: el.dataset.nav ?? '' }))
      setItems((prev) => (prev.map((p) => p.id + p.label).join() === next.map((n) => n.id + n.label).join() ? prev : next))
    }
    read()
    const mo = new MutationObserver(read)
    mo.observe(main, { childList: true, subtree: true })
    return () => mo.disconnect()
  }, [pathname])

  useEffect(() => {
    if (items.length < 3) return
    const release = () => (picked.current = null)
    const onScroll = () => {
      if (picked.current) return setActive(picked.current)
      // The section crossing the line under the sticky bars; near the page end, the first one still on screen.
      const hit = items.find((i) => (document.getElementById(i.id)?.getBoundingClientRect().bottom ?? 0) > OFFSET)
      setActive((hit ?? items[items.length - 1]).id)
    }
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    window.addEventListener('wheel', release, { passive: true })
    window.addEventListener('touchstart', release, { passive: true })
    window.addEventListener('keydown', release)
    return () => {
      window.removeEventListener('scroll', onScroll)
      window.removeEventListener('wheel', release)
      window.removeEventListener('touchstart', release)
      window.removeEventListener('keydown', release)
    }
  }, [items])

  // On a phone the row scrolls sideways: keep the lit chip in view.
  useEffect(() => {
    const a = row.current?.querySelector<HTMLElement>('[aria-current]')
    if (row.current && a) row.current.scrollTo({ left: a.offsetLeft - 16 })
  }, [active])

  if (items.length < 3) return null
  return (
    <nav aria-label="On this page" className="border-b bg-background/90 backdrop-blur supports-[backdrop-filter]:bg-background/75">
      <ol ref={row} className="relative mx-auto flex max-w-[1400px] gap-1 overflow-x-auto px-4 py-1.5 [scrollbar-width:none] sm:px-6">
        {items.map((i) => (
          <li key={i.id} className="shrink-0">
            <a
              href={`#${i.id}`}
              aria-current={active === i.id ? 'location' : undefined}
              onClick={(e) => {
                e.preventDefault()
                const el = document.getElementById(i.id)
                if (!el) return
                picked.current = i.id
                setActive(i.id)
                const smooth = !window.matchMedia('(prefers-reduced-motion: reduce)').matches
                el.scrollIntoView({ behavior: smooth ? 'smooth' : 'auto', block: 'start' })
                el.focus({ preventScroll: true })
              }}
              className={cn(
                'inline-flex min-h-8 items-center rounded-full px-3 text-xs font-medium whitespace-nowrap transition-colors',
                active === i.id ? 'bg-primary text-primary-foreground' : 'text-muted-foreground hover:bg-muted hover:text-foreground',
              )}
            >
              {i.label}
            </a>
          </li>
        ))}
      </ol>
    </nav>
  )
}
