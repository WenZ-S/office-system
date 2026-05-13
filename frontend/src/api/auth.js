import { request } from './http'

export function loginApi(payload) {
  return request('/api/auth/login', {
    method: 'POST',
    body: JSON.stringify(payload)
  })
}

export function logoutApi() {
  return request('/api/auth/logout', {
    method: 'POST'
  })
}

export function getMeApi() {
  return request('/api/auth/me')
}

export function changePasswordApi(payload) {
  return request('/api/auth/password', {
    method: 'PUT',
    body: JSON.stringify(payload)
  })
}
