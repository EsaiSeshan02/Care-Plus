import { VOICE_STATES, VOICE_STATE_META } from '@/services/voiceService'
import { cn } from '@/lib/utils'

const DOT = {
<<<<<<< HEAD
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
=======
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
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

  return (
    <span
      role="status"
<<<<<<< HEAD
      className={cn(
        'inline-flex items-center gap-2 rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-700',
        compact && 'border-0 bg-transparent px-0 py-0',
        className
      )}
=======
      className={cn('inline-flex items-center gap-2.5 text-[13px] text-sand', className)}
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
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
<<<<<<< HEAD
      <span className={compact ? 'sr-only' : undefined}>{statusLabel}</span>
=======
      <span className={compact ? 'sr-only' : undefined}>{meta.status}</span>
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    </span>
  )
}
