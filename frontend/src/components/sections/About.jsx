<<<<<<< HEAD
import { ClipboardCheck, Clock, Eye, HeartHandshake, Target } from 'lucide-react'
import { DEFAULT_CLINIC_PLACEHOLDERS } from '@/lib/site'

export function About({ clinicInfo }) {
  const clinicName = clinicInfo?.name || DEFAULT_CLINIC_PLACEHOLDERS.name
  const introduction = clinicInfo?.introduction || DEFAULT_CLINIC_PLACEHOLDERS.introduction
  const mission = clinicInfo?.mission || DEFAULT_CLINIC_PLACEHOLDERS.mission
  const vision = clinicInfo?.vision || DEFAULT_CLINIC_PLACEHOLDERS.vision
  const philosophy = clinicInfo?.philosophy || DEFAULT_CLINIC_PLACEHOLDERS.philosophy
  const openingHours = clinicInfo?.opening_hours || DEFAULT_CLINIC_PLACEHOLDERS.openingHours
  const weeklyHolidays = clinicInfo?.weekly_holidays || DEFAULT_CLINIC_PLACEHOLDERS.weeklyHolidays
  const procedure = clinicInfo?.appointment_procedure || DEFAULT_CLINIC_PLACEHOLDERS.appointmentProcedure

  return (
    <section id="about" className="border-b border-slate-200 bg-white py-16 sm:py-20">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="max-w-3xl">
          <p className="text-xs font-bold uppercase tracking-wider text-primary">About {clinicName}</p>
          <h2 className="mt-2 font-display text-3xl font-bold tracking-tight text-secondary sm:text-4xl">
            Care built around clarity, respect, and reliable clinical coordination
          </h2>
          <p className="mt-4 text-base leading-relaxed text-slate-600">{introduction}</p>
          {!clinicInfo && (
            <p className="mt-3 inline-block rounded-lg border border-sky-200 bg-sky-50 px-3 py-1.5 text-xs text-secondary">
              Editable clinic placeholder details are displayed until clinic administration updates the Care Plus profile in the database.
            </p>
          )}
        </div>

        <div className="mt-10 grid gap-6 md:grid-cols-3">
          <article className="rounded-2xl border border-slate-200 bg-surface p-6">
            <span className="grid size-10 place-items-center rounded-xl bg-sky-100 text-primary">
              <Target className="size-5" aria-hidden="true" />
            </span>
            <h3 className="mt-4 text-lg font-bold text-secondary">Our Mission</h3>
            <p className="mt-2 text-sm leading-relaxed text-slate-600">{mission}</p>
          </article>

          <article className="rounded-2xl border border-slate-200 bg-surface p-6">
            <span className="grid size-10 place-items-center rounded-xl bg-emerald-100 text-teal-dark">
              <Eye className="size-5" aria-hidden="true" />
            </span>
            <h3 className="mt-4 text-lg font-bold text-secondary">Our Vision</h3>
            <p className="mt-2 text-sm leading-relaxed text-slate-600">{vision}</p>
          </article>

          <article className="rounded-2xl border border-slate-200 bg-surface p-6">
            <span className="grid size-10 place-items-center rounded-xl bg-sky-100 text-secondary">
              <HeartHandshake className="size-5" aria-hidden="true" />
            </span>
            <h3 className="mt-4 text-lg font-bold text-secondary">Patient-Care Philosophy</h3>
            <p className="mt-2 text-sm leading-relaxed text-slate-600">{philosophy}</p>
          </article>
        </div>

        <div className="mt-8 grid gap-6 md:grid-cols-2">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
            <div className="flex items-center gap-2.5">
              <Clock className="size-5 text-primary" aria-hidden="true" />
              <h3 className="text-lg font-bold text-secondary">Operating Hours &amp; Support</h3>
            </div>
            <dl className="mt-4 space-y-2.5 text-sm">
              <div className="flex flex-col justify-between gap-1 border-b border-slate-100 pb-2 sm:flex-row">
                <dt className="font-medium text-slate-600">Standard Consultation Hours</dt>
                <dd className="font-semibold text-slate-900">{openingHours}</dd>
              </div>
              <div className="flex flex-col justify-between gap-1">
                <dt className="font-medium text-slate-600">Weekly Holidays</dt>
                <dd className="font-semibold text-slate-900">{weeklyHolidays}</dd>
              </div>
            </dl>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
            <div className="flex items-center gap-2.5">
              <ClipboardCheck className="size-5 text-teal" aria-hidden="true" />
              <h3 className="text-lg font-bold text-secondary">Appointment Procedures</h3>
            </div>
            <p className="mt-3 text-sm leading-relaxed text-slate-600">{procedure}</p>
            {clinicInfo?.registration_requirements && (
              <p className="mt-2 text-xs text-slate-500">
                Registration requirements: {clinicInfo.registration_requirements}
              </p>
            )}
          </div>
        </div>
=======
export function About() {
  return (
    <section id="about" className="border-t border-line py-32 sm:py-44">
      <div className="mx-auto max-w-4xl px-5 text-center sm:px-8">
        <h2 className="text-balance text-[clamp(2.5rem,6vw,4.75rem)] font-medium leading-[1.04] tracking-[-0.045em] text-cream">
          More than a voice assistant.
        </h2>
        <p className="mx-auto mt-8 max-w-2xl text-pretty text-lg leading-relaxed text-sand sm:text-xl">
          VoxMate AI helps CarePlus Clinic deliver a smoother patient experience through natural
          conversations and reliable appointment management.
        </p>
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
      </div>
    </section>
  )
}
