<<<<<<< HEAD
import { Mail, MapPin, Phone, ShieldAlert } from 'lucide-react'
import { Logo } from './Logo'
import { DEFAULT_CLINIC_PLACEHOLDERS, NAV_LINKS } from '@/lib/site'

export function SiteFooter({ clinicInfo }) {
  const clinicName = clinicInfo?.name || DEFAULT_CLINIC_PLACEHOLDERS.name
  const address = clinicInfo?.address || DEFAULT_CLINIC_PLACEHOLDERS.address
  const phone = clinicInfo?.phone || DEFAULT_CLINIC_PLACEHOLDERS.phone
  const emergencyPhone = clinicInfo?.emergency_phone || DEFAULT_CLINIC_PLACEHOLDERS.emergencyPhone
  const email = clinicInfo?.email || DEFAULT_CLINIC_PLACEHOLDERS.email
  const openingHours = clinicInfo?.opening_hours || DEFAULT_CLINIC_PLACEHOLDERS.openingHours

  return (
    <footer className="border-t border-slate-200 bg-slate-900 text-slate-300">
      <div className="mx-auto grid max-w-7xl gap-10 px-4 py-14 sm:px-6 md:grid-cols-2 lg:grid-cols-4 lg:px-8">
        <div>
          <div className="inline-flex rounded-xl bg-white px-3 py-2">
            <Logo />
          </div>
          <p className="mt-4 text-sm leading-relaxed text-slate-300">
            {clinicInfo?.introduction || DEFAULT_CLINIC_PLACEHOLDERS.introduction}
          </p>
        </div>

        <nav aria-label="Footer Quick Links">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-white">Clinic Navigation</h3>
          <ul className="mt-4 grid grid-cols-2 gap-x-4 gap-y-2.5 text-sm">
=======
import { Logo } from './Logo'
import { NAV_LINKS } from '@/lib/site'
import { CLINIC_PROFILE } from '@/services/sampleData'

export function SiteFooter() {
  return (
    <footer className="border-t border-line">
      <div className="mx-auto grid max-w-7xl gap-12 px-5 py-16 sm:px-8 md:grid-cols-[1.4fr_1fr_1fr]">
        <div>
          <Logo />
          <p className="mt-5 max-w-xs text-sm leading-relaxed text-sand">
            The voice receptionist for {CLINIC_PROFILE.name}.
          </p>
        </div>

        <nav aria-label="Footer">
          <p className="text-sm font-medium text-cream">Explore</p>
          <ul className="mt-4 space-y-3">
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
            {NAV_LINKS.map((link) => (
              <li key={link.id}>
                <a
                  href={`#${link.id}`}
<<<<<<< HEAD
                  className="text-slate-300 transition-colors hover:text-white focus-visible:underline"
=======
                  className="rounded-sm text-sm text-sand outline-none transition-colors hover:text-cream focus-visible:ring-2 focus-visible:ring-ember focus-visible:ring-offset-4 focus-visible:ring-offset-obsidian"
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
                >
                  {link.label}
                </a>
              </li>
            ))}
          </ul>
        </nav>

        <div>
<<<<<<< HEAD
          <h3 className="text-sm font-semibold uppercase tracking-wider text-white">Contact &amp; Hours</h3>
          <ul className="mt-4 space-y-2.5 text-sm">
            <li className="flex items-start gap-2">
              <MapPin className="mt-0.5 size-4 shrink-0 text-sky-400" aria-hidden="true" />
              <span>{address}</span>
            </li>
            <li className="flex items-start gap-2">
              <Phone className="mt-0.5 size-4 shrink-0 text-sky-400" aria-hidden="true" />
              <span>{phone}</span>
            </li>
            <li className="flex items-start gap-2">
              <Mail className="mt-0.5 size-4 shrink-0 text-sky-400" aria-hidden="true" />
              <span>{email}</span>
            </li>
            <li className="pt-1 text-xs text-slate-400">Hours: {openingHours}</li>
          </ul>
        </div>

        <div className="rounded-xl border border-red-900/60 bg-red-950/40 p-5">
          <div className="flex items-center gap-2 text-red-300">
            <ShieldAlert className="size-5 shrink-0" aria-hidden="true" />
            <h3 className="text-sm font-semibold uppercase tracking-wider">Emergency Guidance</h3>
          </div>
          <p className="mt-2.5 text-sm leading-relaxed text-slate-200">
            For life-threatening symptoms, call local emergency services immediately or reach our urgent desk:
          </p>
          <p className="mt-2 font-semibold text-white">{emergencyPhone}</p>
        </div>
      </div>

      <div className="border-t border-slate-800">
        <div className="mx-auto flex max-w-7xl flex-col gap-2 px-4 py-5 text-xs text-slate-400 sm:flex-row sm:items-center sm:justify-between sm:px-6 lg:px-8">
          <p>&copy; {new Date().getFullYear()} {clinicName}. All rights reserved.</p>
          <p>Care Plus Hospital &amp; Patient Reception Platform</p>
=======
          <p className="text-sm font-medium text-cream">{CLINIC_PROFILE.name}</p>
          <p className="mt-4 text-sm leading-relaxed text-sand">{CLINIC_PROFILE.department}</p>
        </div>
      </div>

      <div className="border-t border-line">
        <div className="mx-auto flex max-w-7xl flex-col gap-2 px-5 py-6 text-xs text-dust sm:flex-row sm:items-center sm:justify-between sm:px-8">
          <p>&copy; {new Date().getFullYear()} VoxMate AI. All rights reserved.</p>
          <p>Made for {CLINIC_PROFILE.name}</p>
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        </div>
      </div>
    </footer>
  )
}
