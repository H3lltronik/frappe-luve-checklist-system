/**
 * Composable that provides a Frappe-style call function with the
 * X-Client-Access-Token header for subsequent API calls after token validation.
 */

import { computed } from 'vue'
import { createCall } from 'frappe-ui'
import { useChecklistStore } from '../stores/checklist.store'
import { CLIENT_ACCESS_TOKEN_HEADER } from '../constants'

/**
 * Returns a call(method, args) function that sends the current access token
 * in the X-Client-Access-Token header. Use after the user has passed the start
 * route and the token is stored.
 *
 * If token is null, the returned function will still add the header (empty);
 * the backend will reject. Call only when token is known to be set (e.g. on
 * routes that require prior validation).
 */
export function useClientAccessCall() {
  const store = useChecklistStore()

  const clientCall = computed(() => {
    const token = store.accessToken ?? ''
    return createCall({
      headers: {
        [CLIENT_ACCESS_TOKEN_HEADER]: token,
      },
    })
  })

  return {
    /** Call a whitelisted method with the client access token in headers. */
    call: (method: string, args: Record<string, unknown> = {}) =>
      clientCall.value(method, args),
    token: computed(() => store.accessToken),
  }
}
