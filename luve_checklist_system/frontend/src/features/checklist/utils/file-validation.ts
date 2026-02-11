/**
 * Domain validation for file uploads: mime, count, size.
 * Used at pick time (UI) and before submit (composable).
 */

export interface FileValidationRules {
  allowedMimeTypes: string[]
  maxFiles: number
  maxSizePerFile: number
}

export interface FileValidationResult {
  valid: boolean
  errors: string[]
}

/**
 * Validates a list of files against allowed mimes, max count and max size per file.
 */
export function validateFiles(
  files: File[],
  rules: FileValidationRules
): FileValidationResult {
  const errors: string[] = []
  const { allowedMimeTypes, maxFiles, maxSizePerFile } = rules

  if (files.length === 0) {
    return { valid: true, errors: [] }
  }

  if (files.length > maxFiles) {
    errors.push(`Máximo ${maxFiles} archivo(s) permitido(s). Seleccionaste ${files.length}.`)
  }

  for (const file of files) {
    if (!allowedMimeTypes.includes(file.type)) {
      errors.push(`"${file.name}": tipo no permitido (${file.type}).`)
    }
    if (file.size > maxSizePerFile) {
      const maxMb = (maxSizePerFile / (1024 * 1024)).toFixed(1)
      errors.push(`"${file.name}": supera el tamaño máximo (${maxMb} MB).`)
    }
  }

  return {
    valid: errors.length === 0,
    errors,
  }
}

/**
 * Builds the HTML accept attribute value from allowed mime types.
 */
export function buildAcceptAttribute(allowedMimeTypes: string[]): string {
  return allowedMimeTypes.join(',')
}
