import { CalendarCheck, Clock, MessageSquareHeart, PhoneCall, ShieldCheck, Stethoscope } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { DEFAULT_CLINIC_PLACEHOLDERS } from '@/lib/site'

export function Hero({ clinicInfo, doctorCount = 0, serviceCount = 0 }) {
  const clinicName = clinicInfo?.name || DEFAULT_CLINIC_PLACEHOLDERS.name
  const intro = clinicInfo?.introduction || DEFAULT_CLINIC_PLACEHOLDERS.introduction
  const openingHours = clinicInfo?.opening_hours || DEFAULT_CLINIC_PLACEHOLDERS.openingHours

  return (
    <section
      id="home"
      className="relative overflow-hidden border-b border-slate-200 bg-gradient-to-b from-sky-50 via-white to-slate-50 py-14 sm:py-20"
    >
      <div className="mx-auto grid max-w-7xl items-center gap-12 px-4 sm:px-6 lg:grid-cols-12 lg:px-8">
        <div className="lg:col-span-7">
          <div className="inline-flex items-center gap-2 rounded-full border border-sky-200 bg-white px-3.5 py-1.5 text-xs font-semibold text-secondary shadow-xs">
            <ShieldCheck className="size-4 text-teal" aria-hidden="true" />
            <span>Patient-Centered Outpatient Care &amp; Digital Reception</span>
          </div>

          <h1 className="mt-5 font-display text-4xl font-extrabold tracking-tight text-secondary sm:text-5xl lg:text-[3.25rem] lg:leading-[1.12]">
            Welcome to <span className="text-primary">{clinicName}</span>.
            <span className="mt-1 block text-slate-800">Trusted care, clear scheduling.</span>
          </h1>

          <p className="mt-5 max-w-2xl text-base leading-relaxed text-slate-600 sm:text-lg">
            {intro}
          </p>

          <div className="mt-8 flex flex-wrap items-center gap-3.5">
            <Button asChild size="lg">
              <a href="#appointments">
                <CalendarCheck className="size-5" aria-hidden="true" />
                Book an Appointment
              </a>
            </Button>
            <Button asChild variant="outline" size="lg">
              <a href="#virtual-receptionist">
                <MessageSquareHeart className="size-5 text-primary" aria-hidden="true" />
                Ask Virtual Receptionist
              </a>
            </Button>
          </div>

          <dl className="mt-10 grid grid-cols-1 gap-4 border-t border-slate-200 pt-7 sm:grid-cols-3">
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <dt className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                <Stethoscope className="size-4 text-primary" aria-hidden="true" />
                Specialists
              </dt>
              <dd className="mt-1.5 text-xl font-bold text-secondary">
                {doctorCount > 0 ? `${doctorCount} Active Doctors` : 'Clinic Directory'}
              </dd>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <dt className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                <CalendarCheck className="size-4 text-teal" aria-hidden="true" />
                Consultations
              </dt>
              <dd className="mt-1.5 text-xl font-bold text-secondary">
                {serviceCount > 0 ? `${serviceCount} Services` : 'Verified Slots'}
              </dd>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <dt className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                <Clock className="size-4 text-primary" aria-hidden="true" />
                Clinic Hours
              </dt>
              <dd className="mt-1.5 text-sm font-semibold text-slate-800">{openingHours}</dd>
            </div>
          </dl>
        </div>

        {/* Clean hospital reception illustration card */}
        <div className="lg:col-span-5">
          <div className="rounded-2xl border border-sky-100 bg-white p-6 shadow-md sm:p-8">
            <div className="flex items-center justify-between border-b border-slate-100 pb-4">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-primary">Care Plus Desk</p>
                <h2 className="mt-1 text-xl font-bold text-secondary">How We Can Help You Today</h2>
              </div>
              <span className="grid size-12 place-items-center rounded-xl bg-sky-50 text-primary">
                <PhoneCall className="size-6" aria-hidden="true" />
              </span>
            </div>

            <ul className="mt-5 space-y-3.5 text-sm text-slate-700">
              <li className="flex items-start gap-3 rounded-xl bg-slate-50 p-3.5">
                <span className="mt-0.5 grid size-6 shrink-0 place-items-center rounded-full bg-primary text-xs font-bold text-white">
                  1
                </span>
                <div>
                  <p className="font-semibold text-secondary">Find the Right Doctor &amp; Department</p>
                  <p className="mt-0.5 text-slate-600">
                    Review specialist qualifications, working days, and consultation timings.
                  </p>
                </div>
              </li>
              <li className="flex items-start gap-3 rounded-xl bg-slate-50 p-3.5">
                <span className="mt-0.5 grid size-6 shrink-0 place-items-center rounded-full bg-teal text-xs font-bold text-white">
                  2
                </span>
                <div>
                  <p className="font-semibold text-secondary">Check Live Slot Availability</p>
                  <p className="mt-0.5 text-slate-600">
                    See open appointment times directly from our clinic schedule before booking.
                  </p>
                </div>
              </li>
              <li className="flex items-start gap-3 rounded-xl bg-slate-50 p-3.5">
                <span className="mt-0.5 grid size-6 shrink-0 place-items-center rounded-full bg-secondary text-xs font-bold text-white">
                  3
                </span>
                <div>
                  <p className="font-semibold text-secondary">Voice &amp; Chat Reception Desk</p>
                  <p className="mt-0.5 text-slate-600">
                    Book, reschedule, cancel, or ask clinic questions in natural language.
                  </p>
                </div>
              </li>
            </ul>

            <div className="mt-6 rounded-xl border border-red-200 bg-emergency-soft p-4 text-xs leading-relaxed text-red-900">
              <strong className="font-semibold text-emergency">Medical Emergency Notice:</strong>{' '}
              For chest pain, severe breathing difficulty, or urgent trauma, do not wait for an
              online appointment. Call emergency services or use our Emergency Contact section below.
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
