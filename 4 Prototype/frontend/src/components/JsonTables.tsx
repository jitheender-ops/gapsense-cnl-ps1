import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { humanize } from '@/lib/format'
import { formatCell, headerLabel, isObj, isRows, type Obj } from '@/lib/json'
import type { Json } from '@/lib/types'
import { cn } from '@/lib/utils'

// /api/eval is free-form JSON from data/eval_*.json. Render it as readable tables without
// guessing a fixed schema: arrays of objects become tables, scalars a definition list.

export function RowsTable({ rows, highlight, caption }: { rows: Obj[]; highlight?: (r: Obj) => boolean; caption?: string }) {
  const cols = [...new Set(rows.flatMap((r) => Object.keys(r)))]
  return (
    <div className="overflow-x-auto">
      <Table>
        {caption ? <caption className="mb-2 text-left text-xs text-muted-foreground">{caption}</caption> : null}
        <TableHeader>
          <TableRow>
            {cols.map((c, i) => (
              <TableHead key={c} className={cn(i > 0 && 'text-right')}>
                {headerLabel(c)}
              </TableHead>
            ))}
          </TableRow>
        </TableHeader>
        <TableBody>
          {rows.map((r, ri) => (
            <TableRow key={ri} className={cn(highlight?.(r) && 'bg-info-panel/60 font-medium')}>
              {cols.map((c, i) => (
                <TableCell key={c} className={cn(i > 0 && 'num text-right')}>
                  {r[c] === undefined ? '–' : formatCell(c, r[c])}
                </TableCell>
              ))}
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  )
}

export function JsonTables({ data, depth = 0, skip = [] }: { data: Json; depth?: number; skip?: string[] }) {
  if (isRows(data)) return <RowsTable rows={data} />
  if (!isObj(data)) return <p className="text-sm">{formatCell('', data)}</p>
  const entries = Object.entries(data).filter(([k]) => !skip.includes(k))
  const scalars = entries.filter(([, v]) => !isObj(v) && !isRows(v))
  const nested = entries.filter(([, v]) => isObj(v) || isRows(v))
  return (
    <div className="flex flex-col gap-4">
      {scalars.length ? (
        <dl className="grid grid-cols-2 gap-x-6 gap-y-2 sm:grid-cols-3">
          {scalars.map(([k, v]) => (
            <div key={k} className="min-w-0">
              <dt className="text-xs text-muted-foreground">{headerLabel(k)}</dt>
              <dd className="num truncate text-sm font-medium" title={formatCell(k, v)}>
                {formatCell(k, v)}
              </dd>
            </div>
          ))}
        </dl>
      ) : null}
      {nested.map(([k, v]) => (
        <div key={k} className={cn(depth < 2 && 'border-t pt-3')}>
          <h3 className="mb-2 text-sm font-medium">{humanize(k)}</h3>
          {depth < 3 ? <JsonTables data={v} depth={depth + 1} /> : <p className="text-xs break-all">{JSON.stringify(v)}</p>}
        </div>
      ))}
    </div>
  )
}

