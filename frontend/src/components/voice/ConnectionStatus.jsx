import { VOICE_STATES, VOICE_STATE_META } from '@/services/voiceService'
import { cn } from '@/lib/utils'

const DOT = {
  idle: 'bg-sand',
  busy: 'bg-ember',
  live: 'bg-live',
  off: 'bg-dust',
  error: 'bg-alert',
}

/** Dot plus short label describing the voice connection. Set `compact` to show the dot alone. */
export function ConnectionStatus({ state = VOICE_STATES.IDLE, compact = false, className }) {
  const meta = VOICE_STATE_META[state] || VOICE_STATE_META[VOICE_STATES.IDLE]
  const pulsing = meta.tone === 'busy' || meta.tone === 'live'

  return (
    <span
      role="status"
      className={cn('inline-flex items-center gap-2.5 text-[13px] text-sand', className)}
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
      <span className={compact ? 'sr-only' : undefined}>{meta.status}</span>
    </span>
  )
}
