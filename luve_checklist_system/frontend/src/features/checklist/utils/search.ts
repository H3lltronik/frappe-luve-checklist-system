import Fuse from 'fuse.js'
import type { ChecklistRequirement } from '../types'

/** Quita acentos/diacríticos para búsqueda insensible a tildes (ej. "cedula" matchea "Cédula"). */
export function normalizeForSearch(text: string): string {
  return text.normalize('NFD').replace(/\p{M}/gu, '')
}

/** Opciones por defecto para la búsqueda fuzzy en requerimientos. */
const DEFAULT_FUSE_OPTIONS = {
  keys: ['name', 'description'] as ('name' | 'description')[],
  threshold: 0.4,
}

/**
 * Filtra requerimientos por texto usando búsqueda fuzzy (Fuse.js) en nombre y descripción.
 * La búsqueda es insensible a acentos gracias a normalización NFD.
 */
export function searchRequirements(
  items: ChecklistRequirement[],
  query: string
): ChecklistRequirement[] {
  const trimmed = query.trim()
  if (trimmed.length === 0) return items

  const normalizedQuery = normalizeForSearch(trimmed)
  const listForFuse = items.map((item) => ({
    _original: item,
    name: normalizeForSearch(item.name),
    description: normalizeForSearch(item.description),
  }))

  const fuse = new Fuse(listForFuse, DEFAULT_FUSE_OPTIONS)
  return fuse.search(normalizedQuery).map((r) => r.item._original)
}
