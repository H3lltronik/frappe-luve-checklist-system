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
