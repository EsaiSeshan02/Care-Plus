import { cn } from '@/lib/utils'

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
        </span>
      )}
    </span>
  )
}
