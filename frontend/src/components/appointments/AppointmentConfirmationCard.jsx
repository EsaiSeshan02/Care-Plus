import { AnimatePresence, motion } from 'motion/react'
<<<<<<< HEAD
import { CheckCircle2, X, XCircle } from 'lucide-react'

/**
 * Renders only when a real backend appointment result is returned.
 */
export function AppointmentConfirmationCard({ appointment, onDismiss }) {
  if (!appointment) return null
  const isCancelled = appointment.status === 'cancelled'

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -8 }}
        transition={{ duration: 0.2, ease: 'easeOut' }}
        className={
          isCancelled
            ? 'mt-4 rounded-xl border border-red-200 bg-red-50 p-4'
            : 'mt-4 rounded-xl border border-emerald-200 bg-emerald-50 p-4'
        }
      >
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-2.5">
            {isCancelled ? (
              <XCircle className="size-5 shrink-0 text-emergency" aria-hidden="true" />
            ) : (
              <CheckCircle2 className="size-5 shrink-0 text-teal" aria-hidden="true" />
            )}
            <div>
              <p className="text-sm font-semibold text-slate-900">
                {isCancelled ? 'Appointment cancelled' : 'Appointment confirmed'}
              </p>
              <p className="text-xs text-slate-600">{appointment.clinic || 'Care Plus Clinic'}</p>
            </div>
          </div>
          {onDismiss && (
            <button
              type="button"
              onClick={onDismiss}
              aria-label="Dismiss appointment confirmation"
              className="cursor-pointer rounded-full p-1 text-slate-400 transition-colors hover:text-slate-700 focus-visible:ring-2 focus-visible:ring-primary"
            >
              <X className="size-4" />
            </button>
          )}
        </div>

        <dl className="mt-3 grid grid-cols-1 gap-2.5 text-sm sm:grid-cols-2">
          <div>
            <dt className="text-xs font-medium text-slate-500">Service</dt>
            <dd className="font-medium text-slate-900">{appointment.serviceName}</dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-slate-500">Status</dt>
            <dd className="font-medium capitalize text-slate-900">{appointment.status}</dd>
          </div>
          {appointment.doctorName && (
            <div>
              <dt className="text-xs font-medium text-slate-500">Doctor</dt>
              <dd className="font-medium text-slate-900">{appointment.doctorName}</dd>
            </div>
          )}
          <div>
            <dt className="text-xs font-medium text-slate-500">Time (local)</dt>
            <dd className="tabular-nums font-medium text-slate-900">
              {new Date(appointment.startsAt).toLocaleString()}
            </dd>
          </div>
          <div className="sm:col-span-2">
            <dt className="text-xs font-medium text-slate-500">Appointment ID</dt>
            <dd className="break-all font-mono text-xs text-slate-700">{appointment.id}</dd>
          </div>
        </dl>
      </motion.div>
=======
import { CheckCircle2, X } from 'lucide-react'

const FIELDS = [
  { key: 'doctor', label: 'Doctor' },
  { key: 'date', label: 'Date' },
  { key: 'time', label: 'Time', numeric: true },
  { key: 'reference', label: 'Reference', numeric: true },
]

/**
 * Hidden by default. Renders only when a verified backend confirmation
 * payload (`appointment.verified === true`) is provided.
 */
export function AppointmentConfirmationCard({ appointment, onDismiss }) {
  const isVerified = Boolean(appointment && appointment.verified === true)

  return (
    <AnimatePresence>
      {isVerified && (
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -8 }}
          transition={{ duration: 0.22, ease: 'easeOut' }}
          className="mt-8 rounded-2xl border border-ember/30 bg-ember/[0.06] p-5"
        >
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-center gap-2.5">
              <CheckCircle2 className="size-5 text-ember" aria-hidden="true" />
              <div>
                <p className="text-sm font-medium text-cream">Appointment confirmed</p>
                <p className="text-xs text-sand">{appointment.clinic || 'CarePlus Clinic'}</p>
              </div>
            </div>
            {onDismiss && (
              <button
                type="button"
                onClick={onDismiss}
                aria-label="Dismiss appointment confirmation"
                className="cursor-pointer rounded-full p-1.5 text-dust outline-none transition-colors hover:text-cream focus-visible:ring-2 focus-visible:ring-ember"
              >
                <X className="size-4" />
              </button>
            )}
          </div>

          <dl className="mt-4 grid grid-cols-2 gap-x-6 gap-y-4">
            {FIELDS.map(({ key, label, numeric }) => (
              <div key={key}>
                <dt className="text-xs text-dust">{label}</dt>
                <dd className={`mt-0.5 text-sm text-cream ${numeric ? 'tabular-nums' : ''}`}>
                  {appointment[key]}
                </dd>
              </div>
            ))}
          </dl>
        </motion.div>
      )}
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    </AnimatePresence>
  )
}
