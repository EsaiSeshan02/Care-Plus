import { Badge } from '@/components/ui/badge'
import { VOICE_STATES, VOICE_STATE_META } from '@/services/voiceService'
import { cn } from '@/lib/utils'

const PULSING_STATES = new Set([
  VOICE_STATES.CONNECTING,
  VOICE_STATES.LISTENING,
  VOICE_STATES.THINKING,
  VOICE_STATES.SPEAKING,
])

export function VoiceStatusBadge({ state = VOICE_STATES.IDLE, className }) {
  const meta = VOICE_STATE_META[state] || VOICE_STATE_META[VOICE_STATES.IDLE]
  const isPulsing = PULSING_STATES.has(state)

  return (
    <Badge variant={meta.badgeVariant} className={cn('px-3 py-1 text-xs', className)}>
      <span className="relative flex h-2 w-2">
        {isPulsing && (
          <span
            className={cn(
              'absolute inline-flex h-full w-full animate-ping rounded-full opacity-75',
              meta.dotClass
            )}
          />
        )}
        <span className={cn('relative inline-flex h-2 w-2 rounded-full', meta.dotClass)} />
      </span>
      <span>{meta.label}</span>
    </Badge>
  )
}
