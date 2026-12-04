<<<<<<< HEAD
export function PillButton({ className, children, ...props }) {
  const Comp = props.href ? 'a' : 'button'
  return (
    <Comp
      className={`inline-flex items-center gap-2 rounded-full bg-primary px-5 py-2.5 text-sm font-semibold text-white hover:bg-primary-dark ${className || ''}`}
      {...props}
    >
=======
import { ChevronsRight } from 'lucide-react'
import { cn } from '@/lib/utils'

/**
 * Outlined pill with an ember circle at its leading edge.
 * Renders an anchor when `href` is given, otherwise a button.
 */
export function PillButton({ icon: Icon = ChevronsRight, className, children, ...props }) {
  const Comp = props.href ? 'a' : 'button'
  return (
    <Comp
      className={cn(
        'group inline-flex items-center gap-3.5 rounded-full border border-white/10 bg-white/[0.04] p-1.5 pr-7 text-sm font-medium text-cream outline-none transition-all duration-300',
        'shadow-[inset_0_1px_0_rgb(255_255_255/0.06)] hover:border-ember/50 hover:bg-white/[0.07]',
        'focus-visible:ring-2 focus-visible:ring-ember focus-visible:ring-offset-2 focus-visible:ring-offset-obsidian',
        className
      )}
      {...props}
    >
      <span className="grid size-11 place-items-center rounded-full bg-ember text-obsidian shadow-[0_0_24px_-4px_rgb(232_116_59/0.8)] transition-transform duration-300 group-hover:scale-105">
        <Icon className="size-[18px]" strokeWidth={2.25} aria-hidden="true" />
      </span>
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
      {children}
    </Comp>
  )
}
