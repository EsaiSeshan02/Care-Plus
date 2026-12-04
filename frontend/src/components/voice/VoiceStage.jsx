import { Mic, MicOff, PhoneOff } from 'lucide-react'
import { AnimatePresence, motion } from 'motion/react'
import { Button } from '@/components/ui/button'
<<<<<<< HEAD
=======
import { Serif } from '@/components/ui/Serif'
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
import { ConnectionStatus } from './ConnectionStatus'
import { VoiceOrb } from './VoiceOrb'
import { VoiceWaveform } from './VoiceWaveform'
import { VOICE_STATES, VOICE_STATE_META } from '@/services/voiceService'
import { cn } from '@/lib/utils'

<<<<<<< HEAD
export function VoiceStage({
  voiceState,
  isAvailable,
=======
const PREVIEW_ORDER = [
  VOICE_STATES.IDLE,
  VOICE_STATES.REQUESTING_MICROPHONE,
  VOICE_STATES.CONNECTING,
  VOICE_STATES.LISTENING,
  VOICE_STATES.SPEAKING,
  VOICE_STATES.MUTED,
  VOICE_STATES.DISCONNECTED,
  VOICE_STATES.ERROR,
]

const BUSY_STATES = [
  VOICE_STATES.REQUESTING_MICROPHONE,
  VOICE_STATES.CONNECTING,
  VOICE_STATES.THINKING,
  VOICE_STATES.SPEAKING,
]

export function VoiceStage({
  voiceState,
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
  isMuted,
  errorMessage,
  onStartSession,
  onEndSession,
  onToggleMute,
<<<<<<< HEAD
  statusLabelOverride,
}) {
  const meta = VOICE_STATE_META[voiceState] || VOICE_STATE_META[VOICE_STATES.IDLE]
  const isSessionActive = [
=======
  onSelectVoiceState,
}) {
  const meta = VOICE_STATE_META[voiceState] || VOICE_STATE_META[VOICE_STATES.IDLE]
  const isSessionActive = [
    VOICE_STATES.REQUESTING_MICROPHONE,
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    VOICE_STATES.CONNECTING,
    VOICE_STATES.LISTENING,
    VOICE_STATES.THINKING,
    VOICE_STATES.SPEAKING,
<<<<<<< HEAD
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
=======
    VOICE_STATES.MUTED,
  ].includes(voiceState)
  const canControlAudio = [
    VOICE_STATES.LISTENING,
    VOICE_STATES.THINKING,
    VOICE_STATES.SPEAKING,
    VOICE_STATES.MUTED,
  ].includes(voiceState)
  const isError = voiceState === VOICE_STATES.ERROR

  const orbLabel =
    voiceState === VOICE_STATES.LISTENING
      ? 'Mute microphone'
      : voiceState === VOICE_STATES.MUTED
        ? 'Unmute microphone'
        : isError || voiceState === VOICE_STATES.DISCONNECTED
          ? 'Retry and start conversation'
          : isSessionActive
            ? `Session active, ${meta.label.toLowerCase()}`
            : 'Start conversation'

  const description =
    isMuted && isSessionActive
      ? 'Your microphone is muted. VoxMate cannot hear you.'
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
      : isError && errorMessage
        ? errorMessage
        : meta.description

  return (
<<<<<<< HEAD
    <div className="relative flex flex-col items-center py-2">
      <ConnectionStatus state={voiceState} labelOverride={statusLabelOverride} />

      <div className="relative mt-5 flex w-full items-center justify-center">
=======
    <div className="relative flex flex-col items-center">
      {/* Warm light behind the microphone while a session is open */}
      <div
        aria-hidden="true"
        className={cn(
          'pointer-events-none absolute left-1/2 top-[190px] -z-10 size-[560px] -translate-x-1/2 -translate-y-1/2 rounded-full transition-opacity duration-700 sm:top-[220px]',
          'bg-[radial-gradient(closest-side,rgb(232_116_59/0.16),transparent)]',
          isSessionActive ? 'opacity-100' : 'opacity-0'
        )}
      />

      <ConnectionStatus state={voiceState} />

      <div className="relative mt-6 flex w-full items-center justify-center">
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        <VoiceWaveform
          voiceState={voiceState}
          isMuted={isMuted}
          className="absolute inset-x-0 top-1/2 -translate-y-1/2"
        />
        <VoiceOrb
          voiceState={voiceState}
          isMuted={isMuted}
          ariaLabel={orbLabel}
<<<<<<< HEAD
          disabled={!isAvailable}
=======
          disabled={BUSY_STATES.includes(voiceState)}
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
          onPress={onStartSession}
        />
      </div>

<<<<<<< HEAD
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
=======
      <div className="mt-4 min-h-[132px] text-center" aria-live="polite">
        <AnimatePresence mode="wait">
          <motion.div
            key={voiceState}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.22 }}
          >
            <Serif className={cn('text-5xl sm:text-6xl', isError ? 'text-alert' : 'text-cream')}>
              {meta.label}
            </Serif>
            <p className="mx-auto mt-3 max-w-sm text-[15px] leading-relaxed text-sand">{description}</p>
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
          </motion.div>
        </AnimatePresence>
      </div>

<<<<<<< HEAD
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
=======
      <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
        <Button
          variant="outline"
          size="lg"
          onClick={onToggleMute}
          disabled={!canControlAudio}
          aria-pressed={isMuted}
        >
          {isMuted ? (
            <MicOff className="size-4 text-alert" aria-hidden="true" />
          ) : (
            <Mic className="size-4" aria-hidden="true" />
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
          )}
          {isMuted ? 'Unmute' : 'Mute'}
        </Button>
        <Button
<<<<<<< HEAD
          type="button"
          variant="outline"
          size="sm"
          onClick={onEndSession}
          disabled={!isSessionActive}
          className="hover:border-red-300 hover:bg-red-50 hover:text-emergency"
=======
          variant="outline"
          size="lg"
          onClick={onEndSession}
          disabled={!isSessionActive}
          className="hover:border-alert/60 hover:text-alert"
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        >
          <PhoneOff className="size-4" aria-hidden="true" />
          Disconnect
        </Button>
      </div>
<<<<<<< HEAD
=======

      {onSelectVoiceState && (
        <div
          role="group"
          aria-label="Preview voice state"
          className="mt-12 flex flex-wrap items-center justify-center gap-x-1 gap-y-1 border-t border-line pt-6"
        >
          <span className="mr-3 text-xs text-dust">Preview state</span>
          {PREVIEW_ORDER.map((key) => {
            const itemMeta = VOICE_STATE_META[key]
            if (!itemMeta) return null
            const selected = voiceState === key
            return (
              <button
                key={key}
                type="button"
                onClick={() => onSelectVoiceState(key)}
                aria-pressed={selected}
                className={cn(
                  'cursor-pointer rounded-full px-3 py-1.5 text-xs outline-none transition-colors focus-visible:ring-2 focus-visible:ring-ember',
                  selected
                    ? 'bg-white/10 text-cream'
                    : 'text-dust hover:text-cream'
                )}
              >
                {itemMeta.label}
              </button>
            )
          })}
        </div>
      )}
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    </div>
  )
}
