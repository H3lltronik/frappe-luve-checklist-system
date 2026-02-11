/**
 * Tipos del body de la API de pre-signed URLs (por definir con el backend).
 * Un link por archivo; el orden debe coincidir con el body enviado.
 */
export interface PresignedUrlApiItem {
  url: string
  /** Clave del objeto en S3 (opcional). */
  key?: string
}

/** Respuesta del endpoint que devuelve URLs pre-firmadas para S3. */
export interface PresignedUrlApiResponse {
  uploads: PresignedUrlApiItem[]
}

/** Respuesta cruda del endpoint (Frappe puede devolver message o uploads en raíz). */
export interface PresignedUrlRawResponse {
  message?: { uploads?: PresignedUrlApiItem[] }
  uploads?: PresignedUrlApiItem[]
}

/**
 * Normaliza la respuesta cruda del backend a PresignedUrlApiResponse.
 */
export function parsePresignedUrlResponse(raw: unknown): PresignedUrlApiResponse {
  const obj = raw as PresignedUrlRawResponse
  const list = obj?.message?.uploads ?? obj?.uploads
  if (!Array.isArray(list)) {
    throw new Error('Invalid presigned URL response: missing uploads array')
  }
  const uploads = list.map((item) => {
    if (item && typeof item === 'object' && typeof (item as PresignedUrlApiItem).url === 'string') {
      return { url: (item as PresignedUrlApiItem).url, key: (item as PresignedUrlApiItem).key }
    }
    throw new Error('Invalid presigned URL item: missing url')
  })
  return { uploads }
}

/** Item de dominio: URL + File para subir. */
export interface PresignedUploadItem {
  url: string
  file: File
}

/**
 * Mapea la respuesta de la API a items de dominio (url + file).
 * Los archivos deben estar en el mismo orden que en el body enviado al endpoint.
 */
export function mapPresignedResponseToItems(
  response: PresignedUrlApiResponse,
  filesInOrder: File[]
): PresignedUploadItem[] {
  const { uploads } = response
  if (uploads.length !== filesInOrder.length) {
    throw new Error(
      `Presigned URLs count (${uploads.length}) does not match files count (${filesInOrder.length})`
    )
  }
  return uploads.map((item, i) => {
    const file = filesInOrder[i]
    if (!file) throw new Error(`Missing file at index ${i}`)
    return { url: item.url, file }
  })
}
