/**
 * Appointment confirmation service boundary.
 *
 * Designed so the UI renders an appointment confirmation card ONLY
 * when a verified backend confirmation payload is received.
 */

export function parseVerifiedAppointment(payload) {
  if (!payload || payload.verified !== true) {
    return null
  }

  const { doctor, date, time, reference } = payload
  if (!doctor || !date || !time || !reference) {
    return null
  }

  return {
    verified: true,
    doctor,
    date,
    time,
    reference,
    clinic: payload.clinic || 'CarePlus Clinic',
  }
}
