const backendHost = String(import.meta.env.VITE_BACKEND_HOST ?? '').replace(/\/$/, '')
const apiBaseUrl = String(import.meta.env.VITE_API_BASE_URL ?? '/api').replace(/\/$/, '')

export const API_BASE_URL = backendHost
  ? `${backendHost}/api`
  : apiBaseUrl
