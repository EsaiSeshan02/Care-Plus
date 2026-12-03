import { motion, AnimatePresence } from 'motion/react'
import { CheckCircle2, Calendar, Clock, Stethoscope, Hash, X } from 'lucide-react'
import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'

/**
 * AppointmentConfirmationCard
 *
 * Intentionally hidden by default. Renders only when a verified
 * backend confirmation payload (`appointment.verified === true`) is provided.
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
        >
          <Card className="border-teal-200 bg-teal-50/40">
            <CardContent className="p-5">
              <div className="flex items-start justify-between gap-3">
                <div className="flex items-center gap-2.5">
                  <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-teal-600 text-white shadow-xs">
                    <CheckCircle2 className="h-5 w-5" />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <h3 className="font-display text-sm font-semibold text-slate-900">
                        Appointment Confirmed
                      </h3>
                      <Badge variant="teal" className="text-[11px]">
                        Verified
                      </Badge>
                    </div>
                    <p className="text-xs text-slate-500">
                      {appointment.clinic || 'CarePlus Clinic'}
                    </p>
                  </div>
                </div>

                {onDismiss && (
                  <button
                    type="button"
                    onClick={onDismiss}
                    className="rounded-lg p-1 text-slate-400 hover:bg-white hover:text-slate-600 cursor-pointer"
                    aria-label="Dismiss appointment confirmation"
                  >
                    <X className="h-4 w-4" />
                  </button>
                )}
              </div>

              <div className="mt-4 grid grid-cols-1 gap-3 rounded-xl border border-teal-200/70 bg-white p-4 sm:grid-cols-2 lg:grid-cols-4">
                <div className="flex items-start gap-2.5">
                  <Stethoscope className="mt-0.5 h-4 w-4 shrink-0 text-teal-600" />
                  <div>
                    <p className="text-[11px] font-medium uppercase tracking-wide text-slate-400">
                      Doctor
                    </p>
                    <p className="text-sm font-semibold text-slate-900">
                      {appointment.doctor}
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-2.5">
                  <Calendar className="mt-0.5 h-4 w-4 shrink-0 text-teal-600" />
                  <div>
                    <p className="text-[11px] font-medium uppercase tracking-wide text-slate-400">
                      Date
                    </p>
                    <p className="text-sm font-semibold text-slate-900">
                      {appointment.date}
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-2.5">
                  <Clock className="mt-0.5 h-4 w-4 shrink-0 text-teal-600" />
                  <div>
                    <p className="text-[11px] font-medium uppercase tracking-wide text-slate-400">
                      Time
                    </p>
                    <p className="tabular-nums text-sm font-semibold text-slate-900">
                      {appointment.time}
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-2.5">
                  <Hash className="mt-0.5 h-4 w-4 shrink-0 text-teal-600" />
                  <div>
                    <p className="text-[11px] font-medium uppercase tracking-wide text-slate-400">
                      Reference
                    </p>
                    <p className="font-mono text-sm font-semibold text-slate-900">
                      {appointment.reference}
                    </p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
