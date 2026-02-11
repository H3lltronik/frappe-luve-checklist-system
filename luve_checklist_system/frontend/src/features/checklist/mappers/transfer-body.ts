import type { ChecklistRequirement } from '../types'
import type { PendingUploadsState } from '../stores/checklist.store'

export interface TransferFileItem {
  name: string
  size: number
  mimeType: string
}

export interface TransferRequirementItem {
  requirementId: string
  requirementName: string
  files: TransferFileItem[]
}

/** Body shape for the transfer API (placeholder). */
export interface TransferBody {
  requirements: TransferRequirementItem[]
}

/** Item del body para el endpoint request_upload_urls (1 por archivo). */
export interface RequestUploadUrlsItem {
  name: string
  mime_type: string
  size: number
  requirement_id: string
  requirement_type: string
}

/** Body del POST a request_upload_urls. */
export type RequestUploadUrlsBody = RequestUploadUrlsItem[]

const REQUIREMENT_TYPE = 'process_requirement' as const

/**
 * Mapea TransferBody al formato esperado por request_upload_urls (array plano, 1 item por archivo).
 */
export function mapTransferBodyToRequestUploadUrlsBody(
  body: TransferBody
): RequestUploadUrlsBody {
  return body.requirements.flatMap((req) =>
    req.files.map((f) => ({
      name: f.name,
      mime_type: f.mimeType,
      size: f.size,
      requirement_id: req.requirementId,
      requirement_type: REQUIREMENT_TYPE,
    }))
  )
}

/**
 * Maps store state (requirements + pendingUploads) to the transfer request body.
 * Only includes requirements that have at least one pending file.
 */
export function mapStoreToTransferBody(
  requirements: ChecklistRequirement[],
  pendingUploads: PendingUploadsState
): TransferBody {
  const requirementsWithFiles = requirements.filter((r) => {
    const files = pendingUploads[r.id]
    return files != null && files.length > 0
  })

  return {
    requirements: requirementsWithFiles.map((r) => {
      const files = pendingUploads[r.id] ?? []
      return {
        requirementId: r.id,
        requirementName: r.name,
        files: files.map((f) => ({
          name: f.name,
          size: f.size,
          mimeType: f.type,
        })),
      }
    }),
  }
}

/**
 * Builds FormData for multipart upload (placeholder).
 * Caller can append actual File blobs per requirement.
 */
export function buildTransferFormData(body: TransferBody): FormData {
  const form = new FormData()
  form.append('payload', JSON.stringify(body))
  return form
}
