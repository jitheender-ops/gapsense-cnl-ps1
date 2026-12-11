import type { ReactNode } from 'react'
import { AlertTriangle, RotateCw } from '@/lib/icons'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { ApiError } from '@/lib/api'
import { cn } from '@/lib/utils'

function explain(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 403) return 'Your role cannot open this. Ask the sales head if you need access.'
    if (error.status === 404) return 'This record does not exist or is not assigned to you.'
    return error.message
  }
  return error instanceof Error ? error.message : 'Something failed while loading.'
}

export function ErrorState({ error, onRetry, className }: { error: unknown; onRetry?: () => void; className?: string }) {
  return (
    <div role="alert" className={cn('flex flex-col items-start gap-3 rounded-lg border border-destructive/30 bg-card p-5', className)}>
      <div className="flex items-center gap-2 font-medium text-destructive">
        <AlertTriangle className="size-4" aria-hidden />
        Could not load this
      </div>
      <p className="text-sm text-muted-foreground">{explain(error)}</p>
      {onRetry ? (
        <Button variant="outline" size="sm" onClick={onRetry}>
          <RotateCw aria-hidden /> Try again
        </Button>
      ) : null}
    </div>
  )
}

export function EmptyState({ title, children, action, className }: { title: string; children?: ReactNode; action?: ReactNode; className?: string }) {
  return (
    <div className={cn('flex flex-col items-start gap-2 rounded-lg border border-dashed bg-card/60 p-6', className)}>
      <p className="font-medium">{title}</p>
      {children ? <div className="max-w-prose text-sm text-muted-foreground">{children}</div> : null}
      {action}
    </div>
  )
}

export function BlockSkeleton({ rows = 3, className }: { rows?: number; className?: string }) {
  return (
    <div className={cn('flex flex-col gap-3', className)} aria-busy="true" aria-label="Loading">
      {Array.from({ length: rows }, (_, i) => (
        <Skeleton key={i} className="h-24 w-full rounded-lg" />
      ))}
    </div>
  )
}

export function PageHeader({ title, children, actions }: { title: string; children?: ReactNode; actions?: ReactNode }) {
  return (
    <header className="mb-6 flex flex-wrap items-end justify-between gap-4">
      <div className="min-w-0">
        <h1 className="text-2xl font-semibold tracking-tight text-foreground sm:text-[28px]">{title}</h1>
        {children ? <div className="mt-1 max-w-prose text-sm text-muted-foreground">{children}</div> : null}
      </div>
      {actions ? <div className="flex flex-wrap gap-2">{actions}</div> : null}
    </header>
  )
}

const slug = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')

/** A card-like block of a page. It shows in the page's jump bar as `nav` (default: its title). */
export function Section({ id, title, nav, aside, children, className }: { id?: string; title: string; nav?: string; aside?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <section
      id={id ?? slug(title)}
      data-nav={nav ?? title}
      tabIndex={-1}
      className={cn('scroll-mt-44 rounded-xl border bg-card p-4 outline-none sm:p-5', className)}
      aria-label={title}
    >
      <div className="mb-3 flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="text-base font-semibold">{title}</h2>
        {aside ? <div className="text-xs text-muted-foreground">{aside}</div> : null}
      </div>
      {children}
    </section>
  )
}

/** Footnotes and definitions stay one click away instead of filling the section. */
export function More({ label, children, className }: { label: string; children: ReactNode; className?: string }) {
  return (
    <details className={cn('group mt-3 text-xs text-muted-foreground', className)}>
      <summary className="inline-flex min-h-8 cursor-pointer items-center gap-1 font-medium text-primary marker:content-none">
        <span aria-hidden className="transition-transform group-open:rotate-90 motion-reduce:transition-none">›</span>
        {label}
      </summary>
      <div className="mt-1.5">{children}</div>
    </details>
  )
}
