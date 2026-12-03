import { AnimatePresence, motion } from 'motion/react'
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
    </AnimatePresence>
  )
}
