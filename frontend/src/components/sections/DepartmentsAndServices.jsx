import { Building2, CalendarPlus, Clock, HeartPulse } from 'lucide-react'
import { Button } from '@/components/ui/button'

function formatFee(priceCents) {
  if (priceCents === null || priceCents === undefined) return 'Configured at clinic'
  return `$${(priceCents / 100).toFixed(2)}`
}

export function DepartmentsAndServices({
  departments = [],
  services = [],
  loadingServices = false,
  onSelectService,
}) {
  return (
    <>
      <section id="departments" className="border-b border-slate-200 bg-surface py-16 sm:py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-primary">Medical Departments</p>
              <h2 className="mt-2 font-display text-3xl font-bold tracking-tight text-secondary sm:text-4xl">
                Specialized outpatient care under one roof
              </h2>
            </div>
            <p className="max-w-md text-sm text-slate-600">
              Departments listed here reflect active clinic records configured in the Care Plus database.
            </p>
          </div>

          {departments.length === 0 ? (
            <div className="mt-8 rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-600">
              No medical departments are currently configured in the database. Clinic administrators can add departments from the Staff Admin panel.
            </div>
          ) : (
            <ul className="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {departments.map((dept) => (
                <li
                  key={dept.id}
                  className="flex flex-col rounded-2xl border border-slate-200 bg-white p-6 shadow-xs transition-shadow hover:shadow-md"
                >
                  <div className="flex items-start justify-between gap-3">
                    <span className="grid size-10 place-items-center rounded-xl bg-sky-50 text-primary">
                      <Building2 className="size-5" aria-hidden="true" />
                    </span>
                    {dept.floor_location && (
                      <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-600">
                        {dept.floor_location}
                      </span>
                    )}
                  </div>
                  <h3 className="mt-4 text-lg font-bold text-secondary">{dept.name}</h3>
                  <p className="mt-2 text-sm leading-relaxed text-slate-600">
                    {dept.description || 'Outpatient consultations and diagnostic follow-up.'}
                  </p>
                </li>
              ))}
            </ul>
          )}
        </div>
      </section>

      <section id="services" className="border-b border-slate-200 bg-white py-16 sm:py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-primary">Available Services</p>
              <h2 className="mt-2 font-display text-3xl font-bold tracking-tight text-secondary sm:text-4xl">
                Consultation services &amp; visit durations
              </h2>
            </div>
            <p className="max-w-md text-sm text-slate-600">
              Select any active service below to check real-time slot availability.
            </p>
          </div>

          {loadingServices ? (
            <div className="mt-8 rounded-2xl border border-slate-200 bg-surface p-8 text-center text-sm text-slate-600">
              Loading configured consultation services…
            </div>
          ) : services.length === 0 ? (
            <div className="mt-8 rounded-2xl border border-dashed border-slate-300 bg-surface p-8 text-center text-sm text-slate-600">
              No active consultation services are configured in the database yet.
            </div>
          ) : (
            <ul className="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {services.map((service) => (
                <li
                  key={service.id}
                  className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-surface p-6"
                >
                  <div>
                    <div className="flex items-center justify-between gap-2">
                      <span className="inline-flex items-center gap-1.5 rounded-full bg-sky-100 px-3 py-1 text-xs font-semibold text-secondary">
                        <HeartPulse className="size-3.5 text-primary" aria-hidden="true" />
                        Service
                      </span>
                      <span className="inline-flex items-center gap-1 text-xs font-medium text-slate-600">
                        <Clock className="size-3.5 text-slate-400" aria-hidden="true" />
                        {service.duration_minutes} min
                      </span>
                    </div>
                    <h3 className="mt-4 text-lg font-bold text-secondary">{service.name}</h3>
                    <p className="mt-2 text-sm leading-relaxed text-slate-600">
                      {service.description || 'Clinical consultation and patient evaluation.'}
                    </p>
                  </div>

                  <div className="mt-5 flex items-center justify-between border-t border-slate-200 pt-4">
                    <span className="text-xs font-medium text-slate-500">
                      Fee: <strong className="text-slate-800">{formatFee(service.price_cents)}</strong>
                    </span>
                    <Button
                      type="button"
                      size="sm"
                      onClick={() => {
                        if (onSelectService) onSelectService(service.id)
                        document.getElementById('appointments')?.scrollIntoView({ behavior: 'smooth' })
                      }}
                    >
                      <CalendarPlus className="size-3.5" aria-hidden="true" />
                      Book Service
                    </Button>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </section>
    </>
  )
}
