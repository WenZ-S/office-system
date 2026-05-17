// 认证前端 API 封装：页面不直接 fetch，而是通过这里统一组装路径、查询参数和请求体。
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
