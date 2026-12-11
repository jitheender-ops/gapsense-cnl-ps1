import { useDeferredValue, useState } from 'react'
import { useNavigate } from 'react-router'
import { Building2, Languages, LogOut, MoonStar, Navigation } from '@/lib/icons'
import { CommandDialog, CommandEmpty, CommandGroup, CommandInput, CommandItem, CommandList } from '@/components/ui/command'
import { useAccountSearch } from '@/lib/accounts'
import { LANGS, setPrefs, usePrefs } from '@/lib/prefs'
import { NAV, useLogout } from '@/lib/session'
import type { Me } from '@/lib/types'

export function CommandPalette({ me, open, onOpenChange }: { me: Me; open: boolean; onOpenChange: (o: boolean) => void }) {
  const navigate = useNavigate()
  const logout = useLogout()
  const { theme } = usePrefs()
  const [q, setQ] = useState('')
  const deferred = useDeferredValue(q)
  const canSearch = me.role !== 'partner' && me.role !== 'solution_lead' // the account search API serves seller, head, finance
  const accounts = useAccountSearch(canSearch ? deferred : '', { minLength: 2 })

  // Closing by any route (Escape, clicking outside, the shortcut, picking an item) starts the next search empty.
  const [wasOpen, setWasOpen] = useState(open)
  if (open !== wasOpen) {
    setWasOpen(open)
    if (!open) setQ('')
  }
  const run = (fn: () => void) => {
    onOpenChange(false)
    setQ('')
    fn()
  }

  return (
    <CommandDialog open={open} onOpenChange={onOpenChange} title="Jump to" description="Search screens and accounts">
      {/* Server-side account search: cmdk must not re-filter those rows. */}
      <CommandInput value={q} onValueChange={setQ} placeholder={canSearch ? 'Search screens or accounts…' : 'Search screens…'} />
      <CommandList>
        <CommandEmpty>{accounts.isFetching ? 'Searching…' : 'No match.'}</CommandEmpty>
        <CommandGroup heading="Screens">
          {NAV.filter((n) => n.roles.includes(me.role)).map((n) => (
            <CommandItem key={n.to} value={`screen ${n.label}`} onSelect={() => run(() => navigate(n.to))}>
              <Navigation aria-hidden /> {n.label}
            </CommandItem>
          ))}
        </CommandGroup>
        {canSearch && deferred.trim().length >= 2 && accounts.data?.length ? (
          <CommandGroup heading="Accounts">
            {accounts.data.slice(0, 8).map((a) => (
              <CommandItem
                key={a.party_id}
                value={`account ${a.party_id} ${a.legal_name} ${deferred}`}
                onSelect={() => run(() => navigate(`/accounts/${encodeURIComponent(a.party_id)}`))}
              >
                <Building2 aria-hidden />
                <span className="truncate">{a.legal_name}</span>
                {a.city ? <span className="ml-auto text-xs text-muted-foreground">{a.city}</span> : null}
              </CommandItem>
            ))}
          </CommandGroup>
        ) : null}
        <CommandGroup heading="Preferences">
          <CommandItem value="theme dark light" onSelect={() => run(() => setPrefs({ theme: theme === 'dark' ? 'light' : 'dark' }))}>
            <MoonStar aria-hidden /> Switch to {theme === 'dark' ? 'light' : 'dark'} theme
          </CommandItem>
          {LANGS.map((l) => (
            <CommandItem key={l.id} value={`language reason ${l.name}`} onSelect={() => run(() => setPrefs({ lang: l.id }))}>
              <Languages aria-hidden /> Reasons in {l.name}
            </CommandItem>
          ))}
          <CommandItem value="sign out log out" onSelect={() => run(() => logout.mutate())}>
            <LogOut aria-hidden /> Sign out
          </CommandItem>
        </CommandGroup>
      </CommandList>
    </CommandDialog>
  )
}
