import { MousePointer2 } from 'lucide-react'
import { cn } from '@/lib/utils'

const TONES = {
  ember: { pill: 'bg-ember text-obsidian', cursor: 'text-ember' },
  cream: { pill: 'bg-cream text-obsidian', cursor: 'text-cream' },
  butter: { pill: 'bg-butter text-obsidian', cursor: 'text-butter' },
}

/** Small cursor-tagged pill, like a collaborator's name tag floating over the page. */
export function FloatingLabel({ tone = 'cream', cursor = 'left', className, children }) {
  const t = TONES[tone]
  return (
    <span className={cn('relative inline-flex', className)}>
      <MousePointer2
        aria-hidden="true"
        fill="currentColor"
        strokeWidth={1.5}
        className={cn(
          'absolute -top-3.5 size-4',
          t.cursor,
          cursor === 'left' ? '-left-3' : '-right-3 -scale-x-100'
        )}
      />
      <span
        className={cn(
          'rounded-full px-4 py-1.5 text-xs font-medium shadow-[0_8px_24px_-8px_rgb(0_0_0/0.6)]',
          t.pill
        )}
      >
        {children}
      </span>
    </span>
  )
}
