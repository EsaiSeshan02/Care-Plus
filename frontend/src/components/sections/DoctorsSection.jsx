import { CalendarClock, CheckCircle2, Clock, Stethoscope, UserRound } from 'lucide-react'
import { Button } from '@/components/ui/button'

function formatCurrency(cents) {
  if (cents === null || cents === undefined) return 'See clinic desk'
  return `$${(cents / 100).toFixed(2)}`
}

export function DoctorsSection({ doctors = [], loadingDoctors = false, onBookDoctor }) {
  return (
    <section id="doctors" className="border-b border-slate-200 bg-white py-16 sm:py-20">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-primary">Our Doctors</p>
            <h2 className="mt-2 font-display text-3xl font-bold tracking-tight text-secondary sm:text-4xl">
              Medical specialists &amp; consultation schedules
            </h2>
          </div>
          <p className="max-w-md text-sm text-slate-600">
            Working hours show when a doctor is on duty; open appointment slots are always verified in real time.
          </p>
        </div>

        {loadingDoctors ? (
          <div className="mt-8 rounded-2xl border border-slate-200 bg-surface p-8 text-center text-sm text-slate-600">
            Loading doctor directory…
          </div>
        ) : doctors.length === 0 ? (
          <div className="mt-8 rounded-2xl border border-dashed border-slate-300 bg-surface p-8 text-center text-sm text-slate-600">
            No doctor profiles are configured in the database yet. Clinic administrators can add doctors and schedules via the Staff Admin panel.
          </div>
        ) : (
          <ul className="mt-8 grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {doctors.map((doctor) => {
              const isAvailable = doctor.availability_status === 'available'
              return (
                <li
                  key={doctor.id}
                  className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-surface p-6 shadow-xs"
                >
                  <div>
                    <div className="flex items-start gap-4">
                      {doctor.profile_image_url ? (
                        <img
                          src={doctor.profile_image_url}
                          alt={doctor.full_name}
                          className="size-14 rounded-xl border border-slate-200 object-cover"
                        />
                      ) : (
                        <div className="grid size-14 shrink-0 place-items-center rounded-xl bg-sky-100 text-secondary">
                          <UserRound className="size-7" aria-hidden="true" />
                        </div>
                      )}
                      <div className="min-w-0 flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span
                            className={
                              isAvailable
                                ? 'inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-800'
                                : 'inline-flex items-center rounded-full bg-slate-200 px-2.5 py-0.5 text-[11px] font-semibold text-slate-700'
                            }
                          >
                            {isAvailable && <CheckCircle2 className="size-3" aria-hidden="true" />}
                            {doctor.availability_status}
                          </span>
                          {doctor.department_name && (
                            <span className="text-xs font-medium text-primary">{doctor.department_name}</span>
                          )}
                        </div>
                        <h3 className="mt-1.5 text-lg font-bold text-secondary">{doctor.full_name}</h3>
                        <p className="text-xs font-medium text-slate-600">{doctor.qualification}</p>
                      </div>
                    </div>

                    <div className="mt-4 space-y-2 rounded-xl border border-slate-200 bg-white p-3.5 text-xs text-slate-700">
                      <p className="flex items-center gap-2">
                        <Stethoscope className="size-4 shrink-0 text-primary" aria-hidden="true" />
                        <span>
                          <strong>Specialization:</strong> {doctor.specialization}
                          {doctor.experience_years != null && ` (${doctor.experience_years} yrs exp.)`}
                        </span>
                      </p>
                      <p className="flex items-center gap-2">
                        <CalendarClock className="size-4 shrink-0 text-teal" aria-hidden="true" />
                        <span>
                          <strong>Days:</strong> {doctor.available_days?.join(', ') || 'See schedule'}
                        </span>
                      </p>
                      <p className="flex items-center gap-2">
                        <Clock className="size-4 shrink-0 text-primary" aria-hidden="true" />
                        <span>
                          <strong>Hours:</strong> {doctor.start_time} – {doctor.end_time}
                          {doctor.break_start && doctor.break_end
                            ? ` (Break ${doctor.break_start}–${doctor.break_end})`
                            : ''}
                        </span>
                      </p>
                    </div>
                  </div>

                  <div className="mt-5 flex items-center justify-between border-t border-slate-200 pt-4 text-xs">
                    <span className="text-slate-600">
                      Fee: <strong className="text-slate-900">{formatCurrency(doctor.consultation_fee_cents)}</strong>
                    </span>
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      onClick={() => {
                        if (onBookDoctor) onBookDoctor(doctor)
                        document.getElementById('appointments')?.scrollIntoView({ behavior: 'smooth' })
                      }}
                    >
                      Check Availability
                    </Button>
                  </div>
                </li>
              )
            })}
          </ul>
        )}
      </div>
    </section>
  )
}
