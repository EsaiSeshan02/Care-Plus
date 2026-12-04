import { cn } from '@/lib/utils'

<<<<<<< HEAD
export function Logo({ className, showWordmark = true, showSubtitle = false }) {
  return (
    <span className={cn('inline-flex items-center gap-2.5', className)}>
      <span className="relative grid size-9 shrink-0 place-items-center rounded-xl bg-primary shadow-sm">
        <svg viewBox="0 0 24 24" className="size-5" fill="none" aria-hidden="true">
          <path d="M12 5v14M5 12h14" stroke="#FFFFFF" strokeWidth="2.8" strokeLinecap="round" />
        </svg>
        <span
          aria-hidden="true"
          className="absolute -bottom-0.5 -right-0.5 size-2.5 rounded-full border-2 border-white bg-teal"
        />
      </span>
      {showWordmark && (
        <span className="flex flex-col leading-none">
          <span className="font-display text-lg font-bold tracking-tight text-secondary">
            Care <span className="text-primary">Plus</span>
          </span>
          {showSubtitle && (
            <span className="mt-0.5 text-[11px] font-medium text-slate-500">
              Healthcare &amp; Outpatient Clinic
            </span>
          )}
=======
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
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        </span>
      )}
    </span>
  )
}
