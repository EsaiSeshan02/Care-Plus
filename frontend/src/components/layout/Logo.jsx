import { cn } from '@/lib/utils'

const BARS = [
  { x: 9.5, h: 4 },
  { x: 13, h: 9 },
  { x: 16.5, h: 14 },
  { x: 20, h: 8 },
  { x: 23.5, h: 3 },
]

export function Logo({ className, showWordmark = true }) {
  return (
    <span className={cn('inline-flex items-center gap-2.5', className)}>
      <svg viewBox="0 0 32 32" className="size-8 shrink-0" fill="none" aria-hidden="true">
        <circle cx="16" cy="16" r="15.25" stroke="#E8743B" strokeOpacity=".6" strokeWidth=".9" />
        <g stroke="#E8743B" strokeWidth="2.2" strokeLinecap="round">
          {BARS.map(({ x, h }) => (
            <path key={x} d={`M${x} ${16 - h / 2}v${h}`} />
          ))}
        </g>
      </svg>
      {showWordmark && (
        <span className="text-[17px] font-semibold tracking-[-0.02em] text-cream">
          VoxMate
          <span className="ml-1 font-serif text-[19px] font-normal italic text-ember-soft">AI</span>
        </span>
      )}
    </span>
  )
}
