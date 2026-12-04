import { useEffect, useMemo, useState } from 'react'
import { AlertCircle, Calendar, CheckCircle2, Clock, RefreshCw } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { AppointmentConfirmationCard } from '@/components/appointments/AppointmentConfirmationCard'
import { cancelAppointment, createAppointment, getAvailability, rescheduleAppointment } from '@/services/api'

function localDayRange(dateText) {
  const start = new Date(`${dateText}T00:00:00`)
  const end = new Date(start)
  end.setDate(end.getDate() + 1)
  return { startAt: start.toISOString(), endAt: end.toISOString() }
}

function todayInputValue() {
  const now = new Date()
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60_000)
  return local.toISOString().slice(0, 10)
}

function asUtcTimestamp(timestamp) {
  return /(?:Z|[+-]\d{2}:\d{2})$/i.test(timestamp) ? timestamp : `${timestamp}Z`
}

export function AppointmentsSection({
  services = [],
  doctors = [],
  selectedServiceId,
  onServiceChange,
  selectedDoctorId,
  onDoctorChange,
  selectedSlotId,
  onSlotChange,
  selectedDate,
  onDateChange,
  currentUser,
  onAppointmentMutated,
}) {
  const [slots, setSlots] = useState([])
  const [loadingSlots, setLoadingSlots] = useState(false)
  const [patientName, setPatientName] = useState('')
  const [notes, setNotes] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [confirmed, setConfirmed] = useState(null)
  const [refreshTick, setRefreshTick] = useState(0)

  const date = selectedDate || todayInputValue()
  const activeServiceId = selectedServiceId || services[0]?.id || ''

  const selectedService = useMemo(
    () => services.find((item) => item.id === activeServiceId),
    [services, activeServiceId]
  )

  useEffect(() => {
    if (currentUser?.full_name && !patientName) {
      setPatientName(currentUser.full_name)
    }
  }, [currentUser, patientName])

  useEffect(() => {
    if (!activeServiceId || !date) {
      setSlots([])
      if (onSlotChange) onSlotChange('')
      return
    }
    const controller = new AbortController()
    const range = localDayRange(date)
    setLoadingSlots(true)
    setError('')
    getAvailability({
      ...range,
      serviceId: activeServiceId,
      doctorId: selectedDoctorId || undefined,
      signal: controller.signal,
    })
      .then((items) => {
        setSlots(items)
        if (onSlotChange && !items.some((s) => s.time_slot_id === selectedSlotId)) {
          onSlotChange(items[0]?.time_slot_id || '')
        }
      })
      .catch((cause) => {
        if (!controller.signal.aborted) setError(cause.message)
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoadingSlots(false)
      })
    return () => controller.abort()
  }, [activeServiceId, selectedDoctorId, date, refreshTick])

  async function handleBook(event) {
    event.preventDefault()
    if (!activeServiceId || !selectedSlotId) {
      setError('Please select a service and an available time slot.')
      return
    }
    const resolvedName = (patientName || currentUser?.full_name || '').trim()
    if (!resolvedName && !currentUser?.id) {
      setError('Please enter the patient name before booking.')
      return
    }
    setSubmitting(true)
    setError('')
    try {
      const result = await createAppointment({
        serviceId: activeServiceId,
        timeSlotId: selectedSlotId,
        patientName: resolvedName || undefined,
        userId: currentUser?.id,
        notes: notes.trim() || undefined,
        idempotencyKey: `ui-${globalThis.crypto.randomUUID()}`,
      })
      setConfirmed({
        id: result.id,
        status: result.status,
        serviceName: selectedService?.name || 'Consultation',
        doctorName: result.doctor_name || undefined,
        startsAt: asUtcTimestamp(result.starts_at),
        endsAt: asUtcTimestamp(result.ends_at),
      })
      setNotes('')
      setRefreshTick((t) => t + 1)
      if (onAppointmentMutated) onAppointmentMutated()
    } catch (cause) {
      setError(cause.message)
    } finally {
      setSubmitting(false)
    }
  }

  async function handleCancelConfirmed() {
    if (!confirmed?.id) return
    setSubmitting(true)
    setError('')
    try {
      const result = await cancelAppointment(confirmed.id)
      setConfirmed((curr) => (curr ? { ...curr, status: result.status } : null))
      setRefreshTick((t) => t + 1)
      if (onAppointmentMutated) onAppointmentMutated()
    } catch (cause) {
      setError(cause.message)
    } finally {
      setSubmitting(false)
    }
  }

  async function handleRescheduleConfirmed() {
    if (!confirmed?.id || !selectedSlotId) {
      setError('Select a new available slot above to reschedule this appointment.')
      return
    }
    setSubmitting(true)
    setError('')
    try {
      const result = await rescheduleAppointment(confirmed.id, selectedSlotId)
      setConfirmed((curr) =>
        curr
          ? {
              ...curr,
              status: result.status,
              startsAt: asUtcTimestamp(result.starts_at),
              endsAt: asUtcTimestamp(result.ends_at),
            }
          : null
      )
      setRefreshTick((t) => t + 1)
      if (onAppointmentMutated) onAppointmentMutated()
    } catch (cause) {
      setError(cause.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <section id="appointments" className="border-b border-slate-200 bg-white py-16 sm:py-20">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="max-w-3xl">
          <p className="text-xs font-bold uppercase tracking-wider text-primary">Appointments</p>
          <h2 className="mt-2 font-display text-3xl font-bold tracking-tight text-secondary sm:text-4xl">
            Schedule, reschedule, or manage your clinic visit
          </h2>
          <p className="mt-3 text-sm leading-relaxed text-slate-600">
            All time slots are retrieved directly from the Care Plus scheduling database. You can book directly here or speak with the Virtual Receptionist below.
          </p>
        </div>

        <div className="mt-10 grid gap-8 lg:grid-cols-12">
          <form
            onSubmit={handleBook}
            className="rounded-2xl border border-slate-200 bg-surface p-6 shadow-xs sm:p-8 lg:col-span-7"
          >
            <div className="grid gap-5 sm:grid-cols-2">
              <label className="block text-sm font-medium text-slate-700">
                Service / Consultation Type
                <select
                  value={activeServiceId}
                  onChange={(e) => onServiceChange && onServiceChange(e.target.value)}
                  disabled={services.length === 0}
                  className="mt-1.5 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
                >
                  {services.length === 0 && <option value="">No configured services</option>}
                  {services.map((service) => (
                    <option key={service.id} value={service.id}>
                      {service.name} ({service.duration_minutes} min)
                    </option>
                  ))}
                </select>
              </label>

              {doctors.length > 0 && (
                <label className="block text-sm font-medium text-slate-700">
                  Doctor (Optional Filter)
                  <select
                    value={selectedDoctorId || ''}
                    onChange={(e) => onDoctorChange && onDoctorChange(e.target.value)}
                    className="mt-1.5 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
                  >
                    <option value="">Any available doctor</option>
                    {doctors.map((doc) => (
                      <option key={doc.id} value={doc.id}>
                        {doc.full_name} — {doc.specialization}
                      </option>
                    ))}
                  </select>
                </label>
              )}

              <label className="block text-sm font-medium text-slate-700">
                Preferred Date
                <div className="relative mt-1.5">
                  <input
                    type="date"
                    value={date}
                    onChange={(e) => onDateChange && onDateChange(e.target.value)}
                    className="block w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
                  />
                </div>
              </label>

              <label className="block text-sm font-medium text-slate-700">
                Patient Full Name
                <input
                  type="text"
                  value={patientName}
                  onChange={(e) => setPatientName(e.target.value)}
                  placeholder="Enter patient name"
                  maxLength={120}
                  className="mt-1.5 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
                />
              </label>
            </div>

            <div className="mt-6">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium text-slate-700">Available Time Slots</span>
                <button
                  type="button"
                  onClick={() => setRefreshTick((t) => t + 1)}
                  className="inline-flex cursor-pointer items-center gap-1 text-xs font-semibold text-primary hover:underline"
                >
                  <RefreshCw className="size-3.5" aria-hidden="true" />
                  Refresh slots
                </button>
              </div>

              {loadingSlots ? (
                <p className="mt-3 rounded-xl border border-slate-200 bg-white p-4 text-sm text-slate-500">
                  Checking real-time slot availability…
                </p>
              ) : slots.length === 0 ? (
                <p className="mt-3 rounded-xl border border-dashed border-slate-300 bg-white p-4 text-sm text-slate-600">
                  No open appointment slots found for this date. Try another date or ask the Virtual Receptionist for the earliest available slot.
                </p>
              ) : (
                <div className="mt-3 grid gap-2.5 sm:grid-cols-2 md:grid-cols-3">
                  {slots.map((slot) => {
                    const isSelected = slot.time_slot_id === selectedSlotId
                    return (
                      <button
                        key={slot.time_slot_id}
                        type="button"
                        onClick={() => onSlotChange && onSlotChange(slot.time_slot_id)}
                        className={
                          isSelected
                            ? 'flex cursor-pointer flex-col rounded-xl border-2 border-primary bg-sky-50 p-3 text-left'
                            : 'flex cursor-pointer flex-col rounded-xl border border-slate-200 bg-white p-3 text-left transition-colors hover:border-primary/50'
                        }
                      >
                        <span className="flex items-center gap-1.5 text-sm font-bold text-secondary">
                          <Clock className="size-3.5 text-primary" aria-hidden="true" />
                          {new Date(slot.starts_at).toLocaleTimeString([], {
                            hour: '2-digit',
                            minute: '2-digit',
                          })}
                        </span>
                        <span className="mt-1 text-xs text-slate-600">
                          {slot.doctor_name || slot.service_name}
                        </span>
                        <span className="mt-1 text-[11px] font-medium text-teal-dark">
                          {slot.remaining_capacity} spot{slot.remaining_capacity === 1 ? '' : 's'} left
                        </span>
                      </button>
                    )
                  })}
                </div>
              )}
            </div>

            <label className="mt-5 block text-sm font-medium text-slate-700">
              Visit Reason / Notes (Optional)
              <textarea
                rows={2}
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Reason for visit or accessibility needs"
                maxLength={500}
                className="mt-1.5 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
              />
            </label>

            {error && (
              <p role="alert" className="mt-4 flex items-start gap-2 rounded-lg bg-red-50 p-3 text-sm text-emergency">
                <AlertCircle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
                <span>{error}</span>
              </p>
            )}

            <div className="mt-6 flex flex-wrap items-center gap-3">
              <Button type="submit" size="lg" disabled={submitting || !selectedSlotId}>
                <CheckCircle2 className="size-4" aria-hidden="true" />
                {submitting ? 'Confirming Booking…' : 'Confirm Appointment'}
              </Button>
              <a
                href="#virtual-receptionist"
                className="text-sm font-semibold text-primary hover:underline"
              >
                Or book using Virtual Receptionist &rarr;
              </a>
            </div>
          </form>

          <div className="flex flex-col gap-5 lg:col-span-5">
            <div className="rounded-2xl border border-slate-200 bg-surface p-6">
              <div className="flex items-center gap-2.5 text-secondary">
                <Calendar className="size-5 text-primary" aria-hidden="true" />
                <h3 className="text-lg font-bold">Appointment Policies</h3>
              </div>
              <ul className="mt-4 space-y-2.5 text-sm text-slate-600">
                <li>• Please arrive 10–15 minutes before your scheduled consultation time.</li>
                <li>• Every booking uses atomic slot capacity reservation so slots are never double-booked.</li>
                <li>• Rescheduling or cancellation immediately releases your previous time slot.</li>
                <li>• For urgent medical symptoms, contact our Emergency Desk instead of waiting for a routine slot.</li>
              </ul>
            </div>

            {confirmed && (
              <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
                <AppointmentConfirmationCard
                  appointment={confirmed}
                  onDismiss={() => setConfirmed(null)}
                />
                {confirmed.status === 'confirmed' && (
                  <div className="mt-4 flex flex-wrap gap-2 border-t border-slate-200 pt-4">
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      disabled={submitting || !selectedSlotId}
                      onClick={handleRescheduleConfirmed}
                    >
                      Reschedule to Selected Slot
                    </Button>
                    <Button
                      type="button"
                      size="sm"
                      variant="emergency"
                      disabled={submitting}
                      onClick={handleCancelConfirmed}
                    >
                      Cancel Appointment
                    </Button>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  )
}
