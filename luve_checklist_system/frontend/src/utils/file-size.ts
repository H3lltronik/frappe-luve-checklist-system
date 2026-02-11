import prettyBytes from 'pretty-bytes'

/**
 * Converts a byte count to a human-readable string (e.g. "1.34 kB", "5 MB").
 * Uses SI units (base 10) by default.
 */
export function formatFileSize(bytes: number): string {
  return prettyBytes(bytes)
}
