/**
 * Feature checklist: tipos e interfaces.
 * Tipos compartidos por el store, vistas y componentes de la feature.
 */

// ─── Session / header ─────────────────────────────────────────────────────

/** Datos del usuario actual (header, avatar). */
export interface UserInfo {
  name: string
  avatarUrl: string
}

/** Datos de la empresa (logo, marca, banner). */
export interface CompanyInfo {
  logoUrl: string
  companyName: string
  bannerImg: string
}

// ─── Requirements ─────────────────────────────────────────────────────────

export const RequirementStatus = {
  PENDING: 'PENDING',
  READY: 'READY',
} as const
export type RequirementStatus = (typeof RequirementStatus)[keyof typeof RequirementStatus]

/** Formato de archivo permitido (mime, etiqueta, clase CSS). */
export interface AllowedFormat {
  mime: string
  label: string
  badgeClass: string
}

/** Requerimiento del checklist (modelo del store). */
export interface ChecklistRequirement {
  id: string
  name: string
  description: string
  descriptionImage: string
  maxFiles: number
  /** Tamaño máximo por archivo en bytes. */
  maxSize: number
  mimeTypes: AllowedFormat[]
  status: RequirementStatus
}

/** Resumen de requerimiento para listados (alternativo al modelo completo). */
export interface RequirementItem {
  id: string
  name: string
  description: string
  filesCount: number
  capacityMb: number
  status: RequirementStatus
}

/** Detalle de requerimiento para panel lateral (título, especificación, reglas). */
export interface RequirementDetail {
  id: string
  title: string
  specification: string
  maxFiles: number
  /** Tamaño máximo en bytes. */
  maxSize: number
  allowedFormats: AllowedFormat[]
}

/** Payload para el contenido del panel de detalle (sin id). */
export type RequirementDetailPayload = Pick<
  RequirementDetail,
  'title' | 'specification' | 'maxFiles' | 'maxSize' | 'allowedFormats'
>

// ─── Filter / sort ─────────────────────────────────────────────────────────

export const RequirementFilterStatus = {
  ALL: 'ALL',
  PENDING: 'PENDING',
  READY: 'READY',
} as const
export type RequirementFilterStatus = (typeof RequirementFilterStatus)[keyof typeof RequirementFilterStatus]

export const RequirementSortField = {
  NAME: 'name',
  STATUS: 'status',
  FILES: 'files',
} as const
export type RequirementSortField = (typeof RequirementSortField)[keyof typeof RequirementSortField]

export const SortOrder = {
  ASC: 'asc',
  DESC: 'desc',
} as const
export type SortOrder = (typeof SortOrder)[keyof typeof SortOrder]

/** Estado de filtro, búsqueda y ordenación de la lista de requerimientos. */
export interface RequirementsFilterState {
  filterStatus: RequirementFilterStatus
  sortField: RequirementSortField
  sortOrder: SortOrder
  /** Búsqueda por nombre o descripción (fuzzy). */
  searchQuery: string
}
