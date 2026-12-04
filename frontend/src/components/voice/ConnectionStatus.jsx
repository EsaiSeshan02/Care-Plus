import { VOICE_STATES, VOICE_STATE_META } from '@/services/voiceService'
import { cn } from '@/lib/utils'

const DOT = {
  idle: 'bg-slate-400',
  busy: 'bg-primary',
  live: 'bg-teal',
  off: 'bg-slate-400',
  error: 'bg-emergency',
}

export function ConnectionStatus({
  state = VOICE_STATES.IDLE,
  compact = false,
  className,
  labelOverride,
}) {
  const meta = VOICE_STATE_META[state] || VOICE_STATE_META[VOICE_STATES.IDLE]
  const pulsing = meta.tone === 'busy' || meta.tone === 'live'
  const statusLabel = labelOverride || meta.status

  return (
    <span
      role="status"
      className={cn(
        'inline-flex items-center gap-2 rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-700',
        compact && 'border-0 bg-transparent px-0 py-0',
        className
      )}
    >
      <span className="relative flex size-2">
        {pulsing && (
          <span
            className={cn(
              'absolute inline-flex size-full animate-ping rounded-full opacity-60 motion-reduce:animate-none',
              DOT[meta.tone]
            )}
          />
        )}
        <span className={cn('relative inline-flex size-2 rounded-full', DOT[meta.tone])} />
      </span>
      <span className={compact ? 'sr-only' : undefined}>{statusLabel}</span>
    </span>
  )
}
