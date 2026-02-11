/**
 * Composable to obtain the token from the route, fetch onboarding data,
 * store it in the checklist store, and redirect to invalid-token on failure.
 */

import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useChecklistStore } from '../stores/checklist.store'
import { getOnboardingData } from '../api/clientAccess'

const INVALID_TOKEN_ROUTE_NAME = 'invalid_token'

export function useToken() {
  const route = useRoute()
  const router = useRouter()
  const store = useChecklistStore()

  const isReady = ref(false)
  const isLoading = ref(false)

  const token = computed(() => store.accessToken)
  const clientName = computed(() => store.userInfo.name)

  /**
   * Ensures the current route has a token in query, fetches onboarding data,
   * stores token and onboarding data (client name, company, logo, banner), or redirects to invalid-token.
   * Call this when entering the "/" (entry) route.
   */
  async function ensureOnboardingData(): Promise<void> {
    const queryToken = route.query.token
    const tokenValue =
      typeof queryToken === 'string' ? queryToken.trim() : Array.isArray(queryToken) ? queryToken[0]?.trim() ?? '' : ''

    if (!tokenValue) {
      await router.replace({ name: INVALID_TOKEN_ROUTE_NAME })
      return
    }

    isLoading.value = true
    try {
      const data = await getOnboardingData(tokenValue)
      if (!data) {
        await router.replace({ name: INVALID_TOKEN_ROUTE_NAME })
        return
      }
      store.setAccessToken(tokenValue)
      store.setUserInfo({ name: data.client_name })
      store.setCompanyInfo({
        logoUrl: data.logo,
        companyName: data.company_name,
        bannerImg: data.banner_img,
      })
      isReady.value = true
    } finally {
      isLoading.value = false
    }
  }

  return {
    token,
    clientName,
    isReady,
    isLoading,
    ensureOnboardingData,
  }
}
