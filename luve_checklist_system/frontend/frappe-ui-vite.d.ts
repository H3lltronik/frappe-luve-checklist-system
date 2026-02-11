/**
 * Type declarations for frappe-ui and frappe-ui/vite.
 * Main module is declared here so tsconfig paths can point to this file
 * and we avoid type-checking the library source (strict tsconfig would fail).
 */
declare module 'frappe-ui' {
  export interface CreateCallOptions {
    headers?: Record<string, string>
  }

  export function createCall(
    options?: CreateCallOptions
  ): (method: string, args?: Record<string, unknown>) => Promise<unknown>

  import type { Plugin } from 'vue'
  const plugin: Plugin
  export default plugin
}

declare module 'frappe-ui/vite' {
  import type { Plugin } from 'vite'

  interface FrappeuiPluginOptions {
    lucideIcons?: boolean | object
    frappeProxy?: boolean | { port?: number; source?: string }
    frappeTypes?: boolean | object
    jinjaBootData?: boolean | object
    buildConfig?: boolean | object
  }

  const frappeuiPlugin: (options?: FrappeuiPluginOptions) => Plugin[]
  export default frappeuiPlugin
}
