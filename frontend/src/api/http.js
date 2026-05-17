// 前端请求底座：统一附加 token、处理 JSON/FormData、转换后端错误和 401 登录失效。
const TOKEN_KEY = 'office_token'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY)
}

const fieldNameMap = {
  username: '账号',
  password: '密码',
  oldPassword: '旧密码',
  newPassword: '新密码'
}

function fieldLabel(field) {
  return fieldNameMap[field] || field
}

function validationMessage(item) {
  // 将 FastAPI/Pydantic 的字段校验结果转换为业务用户可读的中文提示。
  const field = Array.isArray(item?.loc) ? item.loc[item.loc.length - 1] : ''
  const label = fieldLabel(field)
  const type = item?.type || ''
  if (type.includes('missing')) return `请输入${label}`
  if (type.includes('too_short') || type.includes('min_length')) return `请输入${label}`
  if (type.includes('too_long') || type.includes('max_length')) return `${label}长度超出限制`
  return item?.msg || `${label}格式不正确`
}

function formatErrorMessage(data) {
  const detail = typeof data === 'object' ? data?.detail : null
  if (Array.isArray(detail)) {
    return validationMessage(detail[0])
  }
  if (typeof detail === 'string') return detail
  return typeof data === 'string' && data ? data : '请求失败'
}

export async function request(path, options = {}) {
  const headers = new Headers(options.headers || {})
  const token = getToken()

  // 普通 JSON 请求自动补 Content-Type，文件上传 FormData 交给浏览器设置边界。
  if (!headers.has('Content-Type') && options.body && !(options.body instanceof FormData)) {
    headers.set('Content-Type', 'application/json')
  }

  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }

  const response = await fetch(path, {
    ...options,
    headers
  })

  if (response.status === 401) {
    // 登录失效时立即清理本地 token，页面层会回到登录态。
    clearToken()
  }

  const contentType = response.headers.get('content-type') || ''
  const data = contentType.includes('application/json') ? await response.json() : await response.text()

  if (!response.ok) {
    const message = formatErrorMessage(data)
    const error = new Error(message)
    error.status = response.status
    error.data = data
    throw error
  }

  return data
}
