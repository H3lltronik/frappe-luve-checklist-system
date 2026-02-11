/**
 * API para transferencia de archivos: presigned URLs y subida a S3.
 */

import {
  CLIENT_ACCESS_TOKEN_HEADER,
  REQUEST_UPLOAD_URLS_METHOD,
} from '../constants'
import type { TransferBody } from '../mappers/transfer-body'
import { mapTransferBodyToRequestUploadUrlsBody } from '../mappers/transfer-body'
import type {
  PresignedUrlApiResponse,
  PresignedUploadItem,
} from '../mappers/presigned-urls'
import { parsePresignedUrlResponse } from '../mappers/presigned-urls'

/**
 * Obtiene URLs pre-firmadas del backend (1 por archivo).
 * Requiere accessToken para el header X-Client-Access-Token.
 */
export async function fetchPresignedUrls(
  accessToken: string,
  body: TransferBody
): Promise<PresignedUrlApiResponse> {
  const requestBody = mapTransferBodyToRequestUploadUrlsBody(body)
  const url = `/api/method/${REQUEST_UPLOAD_URLS_METHOD}`

  const res = await fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      [CLIENT_ACCESS_TOKEN_HEADER]: accessToken,
    },
    body: JSON.stringify(requestBody),
  })

  if (!res.ok) {
    throw new Error(`Request upload URLs failed: ${res.status} ${res.statusText}`)
  }

  const raw = await res.json()
  return parsePresignedUrlResponse(raw)
}

/**
 * Sube un archivo a una URL pre-firmada (S3).
 * PUT con el body del archivo es el patrón habitual para presigned URLs.
 */
export async function uploadFileToPresignedUrl(
  item: PresignedUploadItem
): Promise<void> {
  const { url, file } = item
  const res = await fetch(url, {
    method: 'PUT',
    body: file,
    headers: {
      'Content-Type': file.type,
    },
  })
  if (!res.ok) {
    throw new Error(`Upload failed: ${res.status} ${res.statusText}`)
  }
}
