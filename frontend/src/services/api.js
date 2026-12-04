const API_PREFIX = '/api/v1'

let authToken = null

export function setAuthToken(token) {
  authToken = token || null
}

export function getAuthToken() {
  return authToken
}

async function request(path, options = {}, { allowApplicationFailure = false } = {}) {
  const headers = {
    Accept: 'application/json',
    ...(options.body ? { 'Content-Type': 'application/json' } : {}),
    ...(authToken ? { Authorization: `Bearer ${authToken}` } : {}),
    ...options.headers,
  }
  const response = await fetch(path, {
    ...options,
    headers,
  })
  const payload = await response.json().catch(() => ({}))

  if (!response.ok || (!allowApplicationFailure && payload.success !== true)) {
    const message = payload.message || `Request failed with status ${response.status}`
    const err = new Error(message)
    err.status = response.status
    err.errorCode = payload.error_code
    throw err
  }

  return payload.data
}

export function getServices({ signal } = {}) {
  return request(`${API_PREFIX}/services`, { signal })
}

export function getAvailability({ startAt, endAt, serviceId, doctorId, signal }) {
  const query = new URLSearchParams({ start_at: startAt, end_at: endAt })
  if (serviceId) query.set('service_id', serviceId)
  if (doctorId) query.set('doctor_id', doctorId)
  return request(`${API_PREFIX}/availability?${query}`, { signal })
}

export function createAppointment({ serviceId, timeSlotId, patientName, notes, userId, idempotencyKey }) {
  return request(`${API_PREFIX}/appointments`, {
    method: 'POST',
    headers: idempotencyKey ? { 'Idempotency-Key': idempotencyKey } : {},
    body: JSON.stringify({
      service_id: serviceId,
      time_slot_id: timeSlotId,
      ...(userId ? { user_id: userId } : {}),
      ...(patientName ? { patient_name: patientName } : {}),
      ...(notes ? { notes } : {}),
    }),
  })
}

export function cancelAppointment(appointmentId) {
  return request(`${API_PREFIX}/appointments/${appointmentId}/cancel`, {
    method: 'POST',
  })
}

export function rescheduleAppointment(appointmentId, timeSlotId) {
  return request(`${API_PREFIX}/appointments/${appointmentId}/reschedule`, {
    method: 'PUT',
    body: JSON.stringify({ time_slot_id: timeSlotId }),
  })
}

export function sendAgentTurn({ sessionId, message, userId, metadata }) {
  return request(
    `${API_PREFIX}/agent/turn`,
    {
      method: 'POST',
      body: JSON.stringify({
        session_id: sessionId,
        message,
        ...(userId ? { user_id: userId } : {}),
        metadata,
      }),
    },
    { allowApplicationFailure: true }
  )
}

export function getVoiceStatus({ signal } = {}) {
  return safeGetOptional('/voice/status', { signal })
}

export function createVoiceToken({ sessionId, participantName }) {
  return request(`${API_PREFIX}/voice/token`, {
    method: 'POST',
    body: JSON.stringify({
      session_id: sessionId,
      ...(participantName ? { participant_name: participantName } : {}),
    }),
  })
}

export function registerAccount({ fullName, email, phone, password }) {
  return request(`${API_PREFIX}/auth/register`, {
    method: 'POST',
    body: JSON.stringify({
      full_name: fullName,
      email,
      ...(phone ? { phone } : {}),
      password,
    }),
  })
}

export function loginAccount({ email, password }) {
  return request(`${API_PREFIX}/auth/login`, {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  })
}

export function getMyProfile() {
  return request(`${API_PREFIX}/auth/me`)
}

export function getMyAppointments({ status } = {}) {
  const qs = status ? `?status=${encodeURIComponent(status)}` : ''
  return request(`${API_PREFIX}/appointments${qs}`)
}

export function getMyReminders() {
  return request(`${API_PREFIX}/reminders`)
}

export function updateReminderPreferences(userId, prefs) {
  return request(`${API_PREFIX}/users/${userId}/reminder-preferences`, {
    method: 'PUT',
    body: JSON.stringify(prefs),
  })
}

export function adminGetResource(resource) {
  return request(`${API_PREFIX}/admin/${resource}`)
}

export function adminPostResource(resource, payload) {
  return request(`${API_PREFIX}/admin/${resource}`, {
    method: 'POST',
    body: payload ? JSON.stringify(payload) : undefined,
  })
}

export function adminPutResource(resource, payload) {
  return request(`${API_PREFIX}/admin/${resource}`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  })
}

export function adminDeleteResource(resource) {
  return request(`${API_PREFIX}/admin/${resource}`, {
    method: 'DELETE',
  })
}

export async function safeGetOptional(path, { signal } = {}) {
  try {
    return await request(`${API_PREFIX}${path}`, { signal })
  } catch {
    return null
  }
}
