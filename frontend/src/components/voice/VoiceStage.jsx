import { Mic, MicOff, PhoneOff } from 'lucide-react'
import { AnimatePresence, motion } from 'motion/react'
import { Button } from '@/components/ui/button'
import { ConnectionStatus } from './ConnectionStatus'
import { VoiceOrb } from './VoiceOrb'
import { VoiceWaveform } from './VoiceWaveform'
import { VOICE_STATES, VOICE_STATE_META } from '@/services/voiceService'
import { cn } from '@/lib/utils'

export function VoiceStage({
  voiceState,
  isAvailable,
  isMuted,
  errorMessage,
  onStartSession,
  onEndSession,
  onToggleMute,
  statusLabelOverride,
}) {
  const meta = VOICE_STATE_META[voiceState] || VOICE_STATE_META[VOICE_STATES.IDLE]
  const isSessionActive = [
    VOICE_STATES.CONNECTING,
    VOICE_STATES.LISTENING,
    VOICE_STATES.THINKING,
    VOICE_STATES.SPEAKING,
  ].includes(voiceState)
  const isError = voiceState === VOICE_STATES.ERROR

  const orbLabel = !isAvailable
    ? 'Live voice integration unavailable'
    : voiceState === VOICE_STATES.LISTENING
      ? 'Stop listening'
      : isError || voiceState === VOICE_STATES.DISCONNECTED
        ? 'Reconnect voice session'
        : isSessionActive
          ? `Voice active, ${meta.label.toLowerCase()}`
          : 'Start voice conversation'

  const description =
    isMuted && isSessionActive
      ? 'Your microphone is muted. Care Plus cannot hear you.'
      : isError && errorMessage
        ? errorMessage
        : meta.description

  return (
    <div className="relative flex flex-col items-center py-2">
      <ConnectionStatus state={voiceState} labelOverride={statusLabelOverride} />

      <div className="relative mt-5 flex w-full items-center justify-center">
        <VoiceWaveform
          voiceState={voiceState}
          isMuted={isMuted}
          className="absolute inset-x-0 top-1/2 -translate-y-1/2"
        />
        <VoiceOrb
          voiceState={voiceState}
          isMuted={isMuted}
          ariaLabel={orbLabel}
          disabled={!isAvailable}
          onPress={onStartSession}
        />
      </div>

      <div className="mt-4 min-h-[84px] text-center" aria-live="polite">
        <AnimatePresence mode="wait">
          <motion.div
            key={voiceState}
            initial={{ opacity: 0, y: 4 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.18 }}
          >
            <p className={cn('font-display text-2xl font-bold', isError ? 'text-emergency' : 'text-secondary')}>
              {meta.label}
            </p>
            <p className="mx-auto mt-1.5 max-w-xs text-xs leading-relaxed text-slate-600">{description}</p>
          </motion.div>
        </AnimatePresence>
      </div>

      <div className="mt-4 flex flex-wrap items-center justify-center gap-2.5">
        <Button
          type="button"
          variant="outline"
          size="sm"
          onClick={onToggleMute}
          disabled={!isSessionActive}
          aria-pressed={isMuted}
        >
          {isMuted ? (
            <MicOff className="size-4 text-emergency" aria-hidden="true" />
          ) : (
            <Mic className="size-4 text-primary" aria-hidden="true" />
          )}
          {isMuted ? 'Unmute' : 'Mute'}
        </Button>
        <Button
          type="button"
          variant="outline"
          size="sm"
          onClick={onEndSession}
          disabled={!isSessionActive}
          className="hover:border-red-300 hover:bg-red-50 hover:text-emergency"
        >
          <PhoneOff className="size-4" aria-hidden="true" />
          Disconnect
        </Button>
      </div>
    </div>
  )
}
