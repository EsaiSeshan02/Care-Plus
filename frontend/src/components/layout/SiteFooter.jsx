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
            {NAV_LINKS.map((link) => (
              <li key={link.id}>
                <a
                  href={`#${link.id}`}
                  className="rounded-sm text-sm text-sand outline-none transition-colors hover:text-cream focus-visible:ring-2 focus-visible:ring-ember focus-visible:ring-offset-4 focus-visible:ring-offset-obsidian"
                >
                  {link.label}
                </a>
              </li>
            ))}
          </ul>
        </nav>

        <div>
          <p className="text-sm font-medium text-cream">{CLINIC_PROFILE.name}</p>
          <p className="mt-4 text-sm leading-relaxed text-sand">{CLINIC_PROFILE.department}</p>
        </div>
      </div>

      <div className="border-t border-line">
        <div className="mx-auto flex max-w-7xl flex-col gap-2 px-5 py-6 text-xs text-dust sm:flex-row sm:items-center sm:justify-between sm:px-8">
          <p>&copy; {new Date().getFullYear()} VoxMate AI. All rights reserved.</p>
          <p>Made for {CLINIC_PROFILE.name}</p>
        </div>
      </div>
    </footer>
  )
}
