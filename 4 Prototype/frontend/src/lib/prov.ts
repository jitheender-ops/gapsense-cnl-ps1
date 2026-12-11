import type { ProvKind, Provenance } from './types'

/** Reads a field's tag from an API provenance map; falls back to what the screen knows. */
export const provOf = (p: Provenance | undefined, field: string, fallback: ProvKind): ProvKind => p?.[field] ?? fallback
