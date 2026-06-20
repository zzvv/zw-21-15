import request from './request.js'

export function listNotifications(params) {
  return request.get('/notifications', { params })
}

export function getNotification(id) {
  return request.get(`/notifications/${id}`)
}

export function getNotificationsBySchedule(scheduleId) {
  return request.get(`/notifications/schedule/${scheduleId}`)
}

export function getNotificationStats() {
  return request.get('/notifications/stats')
}