/** Frappe injects csrf_token on window when the app is embedded. */
interface Window {
  csrf_token?: string
}
