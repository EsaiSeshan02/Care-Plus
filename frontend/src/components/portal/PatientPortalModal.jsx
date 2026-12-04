import { useCallback, useEffect, useState } from 'react'
import { AlertCircle, Bell, CalendarCheck, LogOut, UserCheck, X } from 'lucide-react'
import { Button } from '@/components/ui/button'
import {
  cancelAppointment,
  getMyAppointments,
  getMyReminders,
  loginAccount,
  registerAccount,
  setAuthToken,
  updateReminderPreferences,
} from '@/services/api'

export function PatientPortalModal({
  open,
  onClose,
  currentUser,
  onUserAuthenticated,
  onLogout,
  onAppointmentMutated,
}) {
  const [mode, setMode] = useState('login')
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [phone, setPhone] = useState('')
  const [password, setPassword] = useState('')
  const [authError, setAuthError] = useState('')
  const [busy, setBusy] = useState(false)

  const [appointments, setAppointments] = useState([])
  const [reminders, setReminders] = useState([])
  const [loadingData, setLoadingData] = useState(false)
  const [prefSaved, setPrefSaved] = useState('')
  const [prefs, setPrefs] = useState({
    reminder_opt_in: true,
    reminder_channel: 'in_app',
    reminder_offset_minutes: 1440,
  })

  const refreshPortalData = useCallback(async () => {
    if (!currentUser) return
    setLoadingData(true)
    try {
      const [appts, rems] = await Promise.all([getMyAppointments(), getMyReminders()])
      setAppointments(appts || [])
      setReminders(rems || [])
    } catch {
      // Keep UI safe
    } finally {
      setLoadingData(false)
    }
  }, [currentUser])

  useEffect(() => {
    if (open && currentUser) {
      setPrefs({
        reminder_opt_in: currentUser.reminder_opt_in ?? true,
        reminder_channel: currentUser.reminder_channel || 'in_app',
        reminder_offset_minutes: currentUser.reminder_offset_minutes || 1440,
      })
      refreshPortalData()
    }
  }, [open, currentUser, refreshPortalData])

  if (!open) return null

  async function handleAuthSubmit(event) {
    event.preventDefault()
    setAuthError('')
    setBusy(true)
    try {
      const data =
        mode === 'register'
          ? await registerAccount({ fullName, email, phone, password })
          : await loginAccount({ email, password })
      setAuthToken(data.access_token)
      onUserAuthenticated(data.user, data.access_token)
      setPassword('')
    } catch (cause) {
      setAuthError(cause.message)
    } finally {
      setBusy(false)
    }
  }

  async function handleCancelAppt(id) {
    setBusy(true)
    try {
      await cancelAppointment(id)
      await refreshPortalData()
      if (onAppointmentMutated) onAppointmentMutated()
    } catch (cause) {
      setAuthError(cause.message)
    } finally {
      setBusy(false)
    }
  }

  async function handleSavePrefs(event) {
    event.preventDefault()
    if (!currentUser) return
    setBusy(true)
    setPrefSaved('')
    try {
      const updated = await updateReminderPreferences(currentUser.id, prefs)
      onUserAuthenticated(updated)
      setPrefSaved('Reminder preferences updated.')
    } catch (cause) {
      setAuthError(cause.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Care Plus Patient Portal"
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-xs"
    >
      <div className="max-h-[90vh] w-full max-w-3xl overflow-y-auto rounded-2xl border border-slate-200 bg-white p-6 shadow-xl">
        <div className="flex items-center justify-between border-b border-slate-200 pb-4">
          <div className="flex items-center gap-2.5">
            <UserCheck className="size-5 text-primary" aria-hidden="true" />
            <div>
              <h2 className="font-display text-xl font-bold text-secondary">
                {currentUser ? `Welcome, ${currentUser.full_name}` : 'Care Plus Patient Portal'}
              </h2>
              <p className="text-xs text-slate-500">
                {currentUser
                  ? `${currentUser.email || 'Patient Account'} · Record-level protected`
                  : 'Sign in or register to view your appointments and reminder settings'}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {currentUser && (
              <Button type="button" variant="outline" size="sm" onClick={onLogout}>
                <LogOut className="size-4" aria-hidden="true" />
                Sign Out
              </Button>
            )}
            <button
              type="button"
              onClick={onClose}
              aria-label="Close portal"
              className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100"
            >
              <X className="size-5" />
            </button>
          </div>
        </div>

        {authError && (
          <p role="alert" className="mt-4 flex items-center gap-2 rounded-lg bg-red-50 p-3 text-sm text-emergency">
            <AlertCircle className="size-4 shrink-0" aria-hidden="true" />
            <span>{authError}</span>
          </p>
        )}

        {!currentUser ? (
          <div className="mt-5">
            <div className="flex gap-2 border-b border-slate-200 pb-3">
              <Button
                type="button"
                variant={mode === 'login' ? 'default' : 'ghost'}
                size="sm"
                onClick={() => {
                  setMode('login')
                  setAuthError('')
                }}
              >
                Sign In
              </Button>
              <Button
                type="button"
                variant={mode === 'register' ? 'default' : 'ghost'}
                size="sm"
                onClick={() => {
                  setMode('register')
                  setAuthError('')
                }}
              >
                Create Patient Account
              </Button>
            </div>

            <form onSubmit={handleAuthSubmit} className="mt-4 grid gap-4 sm:grid-cols-2">
              {mode === 'register' && (
                <>
                  <label className="block text-sm font-medium text-slate-700">
                    Full Name
                    <input
                      required
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                    />
                  </label>
                  <label className="block text-sm font-medium text-slate-700">
                    Phone Number (Optional)
                    <input
                      value={phone}
                      onChange={(e) => setPhone(e.target.value)}
                      className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                    />
                  </label>
                </>
              )}
              <label className="block text-sm font-medium text-slate-700">
                Email Address
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
              <label className="block text-sm font-medium text-slate-700">
                Password
                <input
                  type="password"
                  required
                  minLength={8}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
              <div className="sm:col-span-2">
                <Button type="submit" disabled={busy}>
                  {busy ? 'Please wait…' : mode === 'register' ? 'Register & Sign In' : 'Sign In'}
                </Button>
              </div>
            </form>
          </div>
        ) : (
          <div className="mt-6 space-y-6">
            {/* Appointments List */}
            <div>
              <div className="flex items-center justify-between">
                <h3 className="flex items-center gap-2 text-base font-bold text-secondary">
                  <CalendarCheck className="size-4 text-primary" aria-hidden="true" />
                  My Appointments
                </h3>
                <button
                  type="button"
                  onClick={refreshPortalData}
                  className="text-xs font-semibold text-primary hover:underline"
                >
                  Refresh
                </button>
              </div>
              {loadingData ? (
                <p className="mt-2 text-sm text-slate-500">Loading your appointments…</p>
              ) : appointments.length === 0 ? (
                <p className="mt-2 rounded-xl border border-dashed border-slate-300 p-4 text-sm text-slate-600">
                  You have no appointments linked to this account yet.
                </p>
              ) : (
                <div className="mt-3 space-y-2.5">
                  {appointments.map((appt) => (
                    <div
                      key={appt.id}
                      className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-surface p-3.5 text-sm"
                    >
                      <div>
                        <p className="font-semibold text-secondary">
                          {appt.service_name || 'Consultation'}
                          {appt.doctor_name ? ` · ${appt.doctor_name}` : ''}
                        </p>
                        <p className="text-xs text-slate-600">
                          {new Date(appt.starts_at).toLocaleString()} · Status:{' '}
                          <span className="font-semibold uppercase">{appt.status}</span>
                        </p>
                      </div>
                      {appt.status === 'confirmed' && (
                        <Button
                          type="button"
                          variant="emergency"
                          size="sm"
                          disabled={busy}
                          onClick={() => handleCancelAppt(appt.id)}
                        >
                          Cancel
                        </Button>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Reminders & Preferences */}
            <div className="grid gap-6 border-t border-slate-200 pt-5 sm:grid-cols-2">
              <form onSubmit={handleSavePrefs} className="space-y-3 rounded-xl border border-slate-200 bg-surface p-4">
                <h3 className="flex items-center gap-2 text-sm font-bold text-secondary">
                  <Bell className="size-4 text-primary" aria-hidden="true" />
                  Reminder Preferences
                </h3>
                <label className="flex items-center gap-2 text-xs font-medium text-slate-700">
                  <input
                    type="checkbox"
                    checked={prefs.reminder_opt_in}
                    onChange={(e) => setPrefs((p) => ({ ...p, reminder_opt_in: e.target.checked }))}
                  />
                  Receive automated appointment reminders
                </label>
                <label className="block text-xs font-medium text-slate-700">
                  Channel
                  <select
                    value={prefs.reminder_channel}
                    onChange={(e) => setPrefs((p) => ({ ...p, reminder_channel: e.target.value }))}
                    className="mt-1 block w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
                  >
                    <option value="in_app">In-App Portal Notification</option>
                    <option value="email">Email (requires SMTP config)</option>
                    <option value="sms">SMS (requires SMS gateway)</option>
                  </select>
                </label>
                <label className="block text-xs font-medium text-slate-700">
                  Lead Time
                  <select
                    value={prefs.reminder_offset_minutes}
                    onChange={(e) =>
                      setPrefs((p) => ({ ...p, reminder_offset_minutes: Number(e.target.value) }))
                    }
                    className="mt-1 block w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
                  >
                    <option value={1440}>24 hours before</option>
                    <option value={120}>2 hours before</option>
                    <option value={60}>1 hour before</option>
                  </select>
                </label>
                <Button type="submit" size="sm" disabled={busy}>
                  Save Preferences
                </Button>
                {prefSaved && <p className="text-xs font-semibold text-teal-dark">{prefSaved}</p>}
              </form>

              <div className="rounded-xl border border-slate-200 bg-surface p-4">
                <h3 className="text-sm font-bold text-secondary">Scheduled Reminders</h3>
                {reminders.length === 0 ? (
                  <p className="mt-2 text-xs text-slate-500">No reminders scheduled.</p>
                ) : (
                  <ul className="mt-2 space-y-2 text-xs text-slate-600">
                    {reminders.slice(0, 6).map((rem) => (
                      <li key={rem.id} className="rounded-lg border border-slate-200 bg-white p-2">
                        <span className="font-semibold uppercase text-secondary">{rem.channel}</span> ·{' '}
                        {new Date(rem.remind_at).toLocaleString()} ·{' '}
                        <span className="font-semibold">{rem.status}</span>
                        {rem.error_message && (
                          <p className="mt-0.5 text-[11px] text-slate-500">{rem.error_message}</p>
                        )}
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
