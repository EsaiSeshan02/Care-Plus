import { Clock, Mail, MapPin, Phone, ShieldAlert } from 'lucide-react'
import { DEFAULT_CLINIC_PLACEHOLDERS } from '@/lib/site'

export function ContactAndEmergencySection({ clinicInfo }) {
  const address = clinicInfo?.address || DEFAULT_CLINIC_PLACEHOLDERS.address
  const phone = clinicInfo?.phone || DEFAULT_CLINIC_PLACEHOLDERS.phone
  const emergencyPhone = clinicInfo?.emergency_phone || DEFAULT_CLINIC_PLACEHOLDERS.emergencyPhone
  const email = clinicInfo?.email || DEFAULT_CLINIC_PLACEHOLDERS.email
  const openingHours = clinicInfo?.opening_hours || DEFAULT_CLINIC_PLACEHOLDERS.openingHours
  const weeklyHolidays = clinicInfo?.weekly_holidays || DEFAULT_CLINIC_PLACEHOLDERS.weeklyHolidays

  return (
    <section id="contact" className="bg-white py-16 sm:py-20">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="grid gap-8 lg:grid-cols-12">
          <div className="rounded-2xl border-2 border-red-200 bg-emergency-soft p-7 lg:col-span-5">
            <div className="flex items-center gap-3">
              <span className="grid size-11 place-items-center rounded-xl bg-emergency text-white">
                <ShieldAlert className="size-6" aria-hidden="true" />
              </span>
              <div>
                <p className="text-xs font-bold uppercase tracking-wider text-emergency">Emergency Desk</p>
                <h2 className="font-display text-2xl font-bold text-slate-900">Urgent Medical Help</h2>
              </div>
            </div>
            <p className="mt-4 text-sm leading-relaxed text-slate-700">
              If you or someone with you is experiencing chest pain, trouble breathing, sudden weakness,
              severe bleeding, or a life-threatening emergency, contact emergency services immediately.
            </p>
            <div className="mt-5 rounded-xl border border-red-200 bg-white p-4">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Clinic Emergency Contact
              </p>
              <p className="mt-1 text-lg font-bold text-emergency">{emergencyPhone}</p>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-surface p-7 lg:col-span-7">
            <p className="text-xs font-bold uppercase tracking-wider text-primary">Contact Us</p>
            <h2 className="mt-1 font-display text-2xl font-bold text-secondary sm:text-3xl">
              Clinic Location &amp; Reception Details
            </h2>

            <dl className="mt-6 grid gap-5 sm:grid-cols-2">
              <div className="flex items-start gap-3 rounded-xl border border-slate-200 bg-white p-4">
                <MapPin className="mt-0.5 size-5 shrink-0 text-primary" aria-hidden="true" />
                <div>
                  <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">Address</dt>
                  <dd className="mt-1 text-sm font-medium text-slate-800">{address}</dd>
                </div>
              </div>

              <div className="flex items-start gap-3 rounded-xl border border-slate-200 bg-white p-4">
                <Phone className="mt-0.5 size-5 shrink-0 text-primary" aria-hidden="true" />
                <div>
                  <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">Phone</dt>
                  <dd className="mt-1 text-sm font-medium text-slate-800">{phone}</dd>
                </div>
              </div>

              <div className="flex items-start gap-3 rounded-xl border border-slate-200 bg-white p-4">
                <Mail className="mt-0.5 size-5 shrink-0 text-teal" aria-hidden="true" />
                <div>
                  <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">Email</dt>
                  <dd className="mt-1 text-sm font-medium text-slate-800">{email}</dd>
                </div>
              </div>

              <div className="flex items-start gap-3 rounded-xl border border-slate-200 bg-white p-4">
                <Clock className="mt-0.5 size-5 shrink-0 text-secondary" aria-hidden="true" />
                <div>
                  <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">Hours &amp; Holidays</dt>
                  <dd className="mt-1 text-sm font-medium text-slate-800">{openingHours}</dd>
                  <dd className="mt-0.5 text-xs text-slate-500">Closed: {weeklyHolidays}</dd>
                </div>
              </div>
            </dl>
          </div>
        </div>
      </div>
    </section>
  )
}
