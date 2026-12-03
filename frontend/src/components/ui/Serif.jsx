import { cn } from '@/lib/utils'

/** Italic serif emphasis for selected words. `gradient` fills it with the warm peach-to-ember wash. */
export function Serif({ gradient = false, className, children }) {
  return (
    <em
      className={cn(
        'font-serif font-normal italic tracking-[-0.01em]',
        gradient &&
          'inline-block bg-linear-to-b from-peach via-ember-soft to-[#d98a58] bg-clip-text pr-[0.12em] pb-[0.1em] -mb-[0.1em] text-transparent',
        className
      )}
    >
      {children}
    </em>
  )
}
