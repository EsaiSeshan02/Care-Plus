import { useEffect, useState } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { Menu, X } from 'lucide-react'
import { Logo } from './Logo'
import { Button } from '@/components/ui/button'
import { ConnectionStatus } from '@/components/voice/ConnectionStatus'
import { useActiveSection } from '@/hooks/useActiveSection'
import { NAV_LINKS } from '@/lib/site'
import { cn } from '@/lib/utils'

const SECTION_IDS = NAV_LINKS.map((link) => link.id)

export function SiteNav({ voiceState }) {
  const [open, setOpen] = useState(false)
  const [scrolled, setScrolled] = useState(false)
  const active = useActiveSection(SECTION_IDS)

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
        'fixed inset-x-0 top-0 z-50 border-b transition-colors duration-300',
        open
          ? 'border-line bg-obsidian'
          : scrolled
            ? 'border-line bg-obsidian/80 backdrop-blur-xl'
            : 'border-transparent bg-transparent'
      )}
    >
      <a
        href="#main"
        className="sr-only rounded-full bg-cream px-4 py-2 text-sm font-medium text-obsidian focus:not-sr-only focus:absolute focus:left-4 focus:top-3"
      >
        Skip to content
      </a>

      <div className="relative mx-auto flex h-[72px] max-w-7xl items-center justify-between px-5 sm:px-8">
        <a
          href="#home"
          aria-label="VoxMate AI, back to top"
          className="rounded-full outline-none focus-visible:ring-2 focus-visible:ring-ember focus-visible:ring-offset-4 focus-visible:ring-offset-obsidian"
        >
          <Logo />
        </a>

        <nav
          aria-label="Primary"
          className="absolute left-1/2 hidden -translate-x-1/2 items-center gap-9 lg:flex"
        >
          {NAV_LINKS.map((link) => (
            <a
              key={link.id}
              href={`#${link.id}`}
              aria-current={active === link.id ? 'true' : undefined}
              className={cn(
                'rounded-sm text-[13px] outline-none transition-colors duration-200 focus-visible:ring-2 focus-visible:ring-ember focus-visible:ring-offset-4 focus-visible:ring-offset-obsidian',
                active === link.id ? 'text-cream' : 'text-sand hover:text-cream'
              )}
            >
              {link.label}
            </a>
          ))}
        </nav>

        <div className="flex items-center gap-4">
          <ConnectionStatus state={voiceState} className="hidden lg:inline-flex" />
          <ConnectionStatus state={voiceState} compact className="lg:hidden" />
          <Button asChild className="hidden lg:inline-flex">
            <a href="#voice-agent">Start Conversation</a>
          </Button>
          <button
            type="button"
            onClick={() => setOpen((v) => !v)}
            aria-expanded={open}
            aria-controls="mobile-menu"
            aria-label={open ? 'Close menu' : 'Open menu'}
            className="grid size-10 cursor-pointer place-items-center rounded-full border border-white/12 text-cream outline-none transition-colors hover:border-ember/50 focus-visible:ring-2 focus-visible:ring-ember lg:hidden"
          >
            {open ? <X className="size-[18px]" /> : <Menu className="size-[18px]" />}
          </button>
        </div>
      </div>

      <AnimatePresence>
        {open && (
          <motion.div
            id="mobile-menu"
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            transition={{ duration: 0.2, ease: 'easeOut' }}
            className="border-t border-line px-5 pb-8 pt-4 sm:px-8 lg:hidden"
          >
            <nav aria-label="Mobile" className="flex flex-col">
              {NAV_LINKS.map((link) => (
                <a
                  key={link.id}
                  href={`#${link.id}`}
                  onClick={close}
                  aria-current={active === link.id ? 'true' : undefined}
                  className={cn(
                    'border-b border-line py-4 text-3xl font-medium tracking-[-0.03em] outline-none transition-colors focus-visible:text-ember',
                    active === link.id ? 'text-cream' : 'text-sand hover:text-cream'
                  )}
                >
                  {link.label}
                </a>
              ))}
            </nav>
            <div className="mt-7 flex items-center justify-between gap-4">
              <ConnectionStatus state={voiceState} />
              <Button asChild size="lg" onClick={close}>
                <a href="#voice-agent">Start Conversation</a>
              </Button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  )
}
