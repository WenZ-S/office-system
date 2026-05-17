// 会议室前端 API 封装：页面不直接 fetch，而是通过这里统一组装路径、查询参数和请求体。
import { request } from './http'

export function getMeetingRoomsApi(params = {}) {
  const query = new URLSearchParams()
  query.set('page', params.page || 1)
  query.set('pageSize', params.pageSize || 50)
  if (params.keyword) query.set('keyword', params.keyword)
  if (params.status) query.set('status', params.status)
  return request(`/api/meeting/rooms?${query.toString()}`)
}

export function createMeetingRoomApi(payload) {
  return request('/api/meeting/rooms', { method: 'POST', body: JSON.stringify(payload) })
}

export function updateMeetingRoomApi(id, payload) {
  return request(`/api/meeting/rooms/${id}`, { method: 'PUT', body: JSON.stringify(payload) })
}

export function deleteMeetingRoomApi(id) {
  return request(`/api/meeting/rooms/${id}`, { method: 'DELETE' })
}

export function getMeetingBookingsCalendarApi(params = {}) {
  const query = new URLSearchParams()
  if (params.roomId) query.set('roomId', params.roomId)
  query.set('startDate', params.startDate)
  query.set('endDate', params.endDate)
  return request(`/api/meeting/bookings/calendar?${query.toString()}`)
}

export function createMeetingBookingApi(payload) {
  return request('/api/meeting/bookings', { method: 'POST', body: JSON.stringify(payload) })
}

export function cancelMeetingBookingApi(id, payload) {
  return request(`/api/meeting/bookings/${id}/cancel`, { method: 'PUT', body: JSON.stringify(payload) })
}
