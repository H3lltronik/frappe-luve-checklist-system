import { useRouter } from 'vue-router'
import { useChecklistStore } from '../stores/checklist.store'
import { RequirementStatus } from '../types'
import { validateFiles } from '../utils/file-validation'
import { mapStoreToTransferBody } from '../mappers/transfer-body'
import { mapPresignedResponseToItems } from '../mappers/presigned-urls'
import { fetchPresignedUrls } from '../api/transfer'
import { uploadFileToPresignedUrl } from '../api/transfer'
import { toast } from 'vue-sonner'

/**
 * Composable para "Iniciar transferencia": valida, obtiene presigned URLs,
 * sube archivos con progreso, toast y redirección a partially_finished o complete.
 */
export function useStartTransfer(): {
  startTransfer: () => Promise<boolean>
} {
  const router = useRouter()
  const store = useChecklistStore()

  async function startTransfer(): Promise<boolean> {
    const { requirements, pendingUploads, getPendingFiles } = store

    const allErrors: string[] = []
    for (const req of requirements) {
      const files = getPendingFiles(req.id)
      if (files.length === 0) continue
      const result = validateFiles(files, {
        allowedMimeTypes: req.mimeTypes.map((m) => m.mime),
        maxFiles: req.maxFiles,
        maxSizePerFile: req.maxSize,
      })
      if (!result.valid) {
        allErrors.push(`[${req.name}]: ${result.errors.join(' ')}`)
      }
    }

    if (allErrors.length > 0) {
      allErrors.forEach((msg) => toast.error(msg))
      return false
    }

    const body = mapStoreToTransferBody(requirements, pendingUploads)
    if (body.requirements.length === 0) {
      toast.info('No hay archivos pendientes para transferir.')
      return false
    }

    const accessToken = store.accessToken
    if (!accessToken) {
      toast.error('Sesión no válida. Falta token de acceso.')
      return false
    }

    const flatFiles = body.requirements.flatMap((r) => getPendingFiles(r.requirementId))

    store.setSendingFiles(true)
    store.setUploadProgress(0)

    try {
      const response = await fetchPresignedUrls(accessToken, body)
      const items = mapPresignedResponseToItems(response, flatFiles)

      const total = items.length
      for (let i = 0; i < items.length; i++) {
        const item = items[i]
        if (item) await uploadFileToPresignedUrl(item)
        store.setUploadProgress(((i + 1) / total) * 100)
      }

      store.setUploadProgress(100)

      await new Promise((r) => setTimeout(r, 2000))
      toast.success('Archivos subidos correctamente.')

      const completedCount = requirements.filter(
        (r) => r.status === RequirementStatus.READY
      ).length
      const totalCount = requirements.length
      const routeName =
        completedCount >= totalCount ? 'complete' : 'partially_finished'
      await router.push({ name: routeName })

      store.clearPendingUploads()
      return true
    } catch (err) {
      const message =
        err instanceof Error ? err.message : 'Error al subir los archivos.'
      toast.error(message)
      return false
    } finally {
      store.setSendingFiles(false)
      store.setUploadProgress(0)
    }
  }

  return { startTransfer }
}
