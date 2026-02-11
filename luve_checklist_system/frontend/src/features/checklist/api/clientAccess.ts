/**
 * API for client access (onboarding data and token-based access).
 * All requests must send X-Client-Access-Token when using token-based access.
 */

import { CLIENT_ACCESS_TOKEN_HEADER, GET_ONBOARDING_DATA_METHOD } from '../constants'

export interface OnboardingData {
  client_name: string
  company_name: string
  logo: string
  banner_img: string
}

interface FrappeMessageResponse {
  message?: OnboardingData
}

function getFrappeHeaders(extraHeaders: Record<string, string> = {}): Record<string, string> {
  const headers: Record<string, string> = {
    Accept: 'application/json',
    'Content-Type': 'application/json; charset=utf-8',
    'X-Frappe-Site-Name': typeof window !== 'undefined' ? window.location.hostname : '',
    ...extraHeaders,
  }
  if (
    typeof window !== 'undefined' &&
    window.csrf_token &&
    window.csrf_token !== '{{ csrf_token }}'
  ) {
    headers['X-Frappe-CSRF-Token'] = window.csrf_token
  }
  return headers
}

/**
 * Fetches onboarding data for the given token (client name, company, logo, banner).
 * Returns null on any error or invalid response.
 */
export async function getOnboardingData(token: string): Promise<OnboardingData | null> {
  const url = `/api/method/${GET_ONBOARDING_DATA_METHOD}`
  const res = await fetch(url, {
    method: 'GET',
    headers: getFrappeHeaders({ [CLIENT_ACCESS_TOKEN_HEADER]: token }),
  })

  if (!res.ok) {
    return null
  }

  let data: FrappeMessageResponse
  try {
    data = (await res.json()) as FrappeMessageResponse
  } catch {
    return null
  }

  const message = data?.message
  if (
    message &&
    typeof message.client_name === 'string' &&
    typeof message.company_name === 'string' &&
    typeof message.logo === 'string' &&
    typeof message.banner_img === 'string'
  ) {
    return message
  }
  return null
}
