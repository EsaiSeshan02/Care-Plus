import { useEffect, useState } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { CalendarCheck, Clock, Menu, Phone, ShieldAlert, X } from 'lucide-react'
import { Logo } from './Logo'
import { Button } from '@/components/ui/button'
import { useActiveSection } from '@/hooks/useActiveSection'
import { DEFAULT_CLINIC_PLACEHOLDERS, NAV_LINKS } from '@/lib/site'
import { cn } from '@/lib/utils'

const SECTION_IDS = NAV_LINKS.map((link) => link.id)

export function SiteNav({ clinicInfo, onOpenPortal, onOpenAdmin, currentUser }) {
  const [open, setOpen] = useState(false)
  const [scrolled, setScrolled] = useState(false)
  const active = useActiveSection(SECTION_IDS)

  const phone = clinicInfo?.phone || DEFAULT_CLINIC_PLACEHOLDERS.phone
  const emergencyPhone = clinicInfo?.emergency_phone || DEFAULT_CLINIC_PLACEHOLDERS.emergencyPhone
  const openingHours = clinicInfo?.opening_hours || DEFAULT_CLINIC_PLACEHOLDERS.openingHours

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 12)
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  useEffect(() => {
    if (!open) return undefined
    const onKey = (e) => e.key === 'Escape' && setOpen(false)
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open])

  const close = () => setOpen(false)

  return (
    <header
      className={cn(
        'sticky top-0 z-50 border-b border-slate-200 bg-white/95 backdrop-blur-md transition-shadow duration-200',
        scrolled && 'shadow-sm'
      )}
    >
      <a
        href="#main"
        className="sr-only rounded-md bg-primary px-4 py-2 text-sm font-semibold text-white focus:not-sr-only focus:absolute focus:left-4 focus:top-2"
      >
        Skip to content
      </a>

      {/* Hospital contact & emergency top strip */}
      <div className="border-b border-slate-200 bg-secondary text-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 py-1.5 text-xs sm:px-6 lg:px-8">
          <div className="flex flex-wrap items-center gap-x-5 gap-y-1">
            <span className="inline-flex items-center gap-1.5 text-sky-100">
              <Clock className="size-3.5 text-teal" aria-hidden="true" />
              <span>{openingHours}</span>
            </span>
            <span className="hidden items-center gap-1.5 text-sky-100 sm:inline-flex">
              <Phone className="size-3.5 text-sky-300" aria-hidden="true" />
              <span>Reception: {phone}</span>
            </span>
          </div>
          <div className="flex items-center gap-3">
            <a
              href="#contact"
              className="inline-flex items-center gap-1.5 rounded bg-emergency px-2.5 py-0.5 font-semibold text-white transition-colors hover:bg-red-700"
            >
              <ShieldAlert className="size-3.5" aria-hidden="true" />
              <span>Emergency: {emergencyPhone}</span>
            </a>
          </div>
        </div>
      </div>

      {/* Main hospital navigation */}
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
        <a
          href="#home"
          aria-label="Care Plus, back to top"
          className="shrink-0 rounded-lg outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        >
          <Logo showSubtitle />
        </a>

        <nav aria-label="Primary" className="hidden items-center gap-1 xl:flex">
          {NAV_LINKS.map((link) => (
            <a
              key={link.id}
              href={`#${link.id}`}
              aria-current={active === link.id ? 'true' : undefined}
              className={cn(
                'rounded-md px-2.5 py-1.5 text-[13px] font-medium transition-colors outline-none focus-visible:ring-2 focus-visible:ring-primary',
                active === link.id
                  ? 'bg-sky-50 text-primary'
                  : 'text-slate-700 hover:bg-slate-100 hover:text-secondary'
              )}
            >
              {link.label}
            </a>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          {onOpenPortal && (
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={onOpenPortal}
              className="hidden sm:inline-flex"
            >
              {currentUser ? `Account (${currentUser.full_name.split(' ')[0]})` : 'Patient Portal'}
            </Button>
          )}
          {onOpenAdmin && (
            <Button
              type="button"
              variant="ghost"
              size="sm"
              onClick={onOpenAdmin}
              className="hidden md:inline-flex"
            >
              Staff Admin
            </Button>
          )}
          <Button asChild size="sm" className="hidden sm:inline-flex">
            <a href="#appointments">
              <CalendarCheck className="size-4" aria-hidden="true" />
              Book Visit
            </a>
          </Button>
          <button
            type="button"
            onClick={() => setOpen((v) => !v)}
            aria-expanded={open}
            aria-controls="mobile-menu"
            aria-label={open ? 'Close menu' : 'Open menu'}
            className="grid size-10 cursor-pointer place-items-center rounded-lg border border-slate-200 text-slate-700 outline-none transition-colors hover:bg-slate-100 focus-visible:ring-2 focus-visible:ring-primary xl:hidden"
          >
            {open ? <X className="size-5" /> : <Menu className="size-5" />}
          </button>
        </div>
      </div>

      <AnimatePresence>
        {open && (
          <motion.div
            id="mobile-menu"
            initial={{ opacity: 0, y: -6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -6 }}
            transition={{ duration: 0.16, ease: 'easeOut' }}
            className="border-t border-slate-200 bg-white px-4 pb-6 pt-3 shadow-lg sm:px-6 xl:hidden"
          >
            <nav aria-label="Mobile" className="grid gap-1 sm:grid-cols-2">
              {NAV_LINKS.map((link) => (
                <a
                  key={link.id}
                  href={`#${link.id}`}
                  onClick={close}
                  aria-current={active === link.id ? 'true' : undefined}
                  className={cn(
                    'rounded-lg px-3 py-2.5 text-base font-medium outline-none transition-colors focus-visible:ring-2 focus-visible:ring-primary',
                    active === link.id
                      ? 'bg-sky-50 text-primary'
                      : 'text-slate-700 hover:bg-slate-50 hover:text-secondary'
                  )}
                >
                  {link.label}
                </a>
              ))}
            </nav>
            <div className="mt-4 flex flex-wrap gap-2 border-t border-slate-200 pt-4">
              <Button asChild className="flex-1" onClick={close}>
                <a href="#appointments">Book Appointment</a>
              </Button>
              {onOpenPortal && (
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => {
                    close()
                    onOpenPortal()
                  }}
                >
                  {currentUser ? 'My Account' : 'Patient Portal'}
                </Button>
              )}
              {onOpenAdmin && (
                <Button
                  type="button"
                  variant="ghost"
                  onClick={() => {
                    close()
                    onOpenAdmin()
                  }}
                >
                  Staff Admin
                </Button>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  )
}
