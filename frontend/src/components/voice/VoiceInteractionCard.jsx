import { motion } from 'motion/react'
import {
  Mic,
  MicOff,
  PhoneOff,
  AlertCircle,
  Loader2,
  Volume2,
  Sparkles,
  WifiOff,
} from 'lucide-react'
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
} from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { VoiceStatusBadge } from './VoiceStatusBadge'
import { VOICE_STATES, VOICE_STATE_META } from '@/services/voiceService'
import { cn } from '@/lib/utils'

const STATE_ORDER = [
  VOICE_STATES.IDLE,
  VOICE_STATES.CONNECTING,
  VOICE_STATES.LISTENING,
  VOICE_STATES.THINKING,
  VOICE_STATES.SPEAKING,
  VOICE_STATES.DISCONNECTED,
  VOICE_STATES.ERROR,
]

function VoiceOrb({ voiceState }) {
  const isListening = voiceState === VOICE_STATES.LISTENING
  const isSpeaking = voiceState === VOICE_STATES.SPEAKING
  const isConnecting = voiceState === VOICE_STATES.CONNECTING
  const isThinking = voiceState === VOICE_STATES.THINKING
  const isError = voiceState === VOICE_STATES.ERROR
  const isDisconnected = voiceState === VOICE_STATES.DISCONNECTED

  const isAnimated = isListening || isSpeaking || isConnecting || isThinking

  const renderCenterIcon = () => {
    if (isConnecting) return <Loader2 className="h-7 w-7 animate-spin text-sky-600" />
    if (isThinking) return <Sparkles className="h-7 w-7 text-amber-600" />
    if (isSpeaking) return <Volume2 className="h-7 w-7 text-emerald-600" />
    if (isError) return <AlertCircle className="h-7 w-7 text-rose-600" />
    if (isDisconnected) return <WifiOff className="h-7 w-7 text-slate-400" />
    if (isListening) return <Mic className="h-7 w-7 text-teal-600" />
    return <Mic className="h-7 w-7 text-slate-600" />
  }

  const ringColor = isError
    ? 'border-rose-200 bg-rose-50/70'
    : isConnecting
      ? 'border-sky-200 bg-sky-50/70'
      : isThinking
        ? 'border-amber-200 bg-amber-50/70'
        : isListening || isSpeaking
          ? 'border-teal-200 bg-teal-50/70'
          : 'border-slate-200 bg-slate-50'

  return (
    <div className="relative flex h-28 w-28 items-center justify-center">
      {isAnimated && (
        <motion.span
          className={cn(
            'absolute inset-0 rounded-full border',
            isConnecting
              ? 'border-sky-300/60'
              : isThinking
                ? 'border-amber-300/60'
                : 'border-teal-400/50'
          )}
          initial={{ scale: 0.9, opacity: 0.6 }}
          animate={{ scale: [0.95, 1.18, 0.95], opacity: [0.65, 0.15, 0.65] }}
          transition={{ duration: 2.2, repeat: Infinity, ease: 'easeInOut' }}
        />
      )}

      <motion.div
        className={cn(
          'relative flex h-20 w-20 items-center justify-center rounded-full border shadow-xs transition-colors',
          ringColor
        )}
        animate={isSpeaking ? { scale: [1, 1.04, 1] } : { scale: 1 }}
        transition={{ duration: 1.2, repeat: isSpeaking ? Infinity : 0, ease: 'easeInOut' }}
      >
        {renderCenterIcon()}
      </motion.div>
    </div>
  )
}

export function VoiceInteractionCard({
  voiceState,
  isMuted,
  errorMessage,
  onStartSession,
  onEndSession,
  onToggleMute,
  onSelectVoiceState,
}) {
  const meta = VOICE_STATE_META[voiceState] || VOICE_STATE_META[VOICE_STATES.IDLE]

  const isSessionActive =
    voiceState === VOICE_STATES.CONNECTING ||
    voiceState === VOICE_STATES.LISTENING ||
    voiceState === VOICE_STATES.THINKING ||
    voiceState === VOICE_STATES.SPEAKING

  const primaryButtonLabel =
    voiceState === VOICE_STATES.LISTENING
      ? 'Pause Listening'
      : voiceState === VOICE_STATES.ERROR || voiceState === VOICE_STATES.DISCONNECTED
        ? 'Reconnect Session'
        : isSessionActive
          ? 'Session Active'
          : 'Start Conversation'

  return (
    <Card className="overflow-hidden">
      <CardHeader className="flex flex-row items-start justify-between gap-4 border-b border-slate-100 pb-5">
        <div>
          <CardTitle className="text-lg">Voice Receptionist Console</CardTitle>
          <CardDescription className="mt-1">
            Manage real-time patient voice intake and appointment triage for CarePlus Clinic.
          </CardDescription>
        </div>
        <VoiceStatusBadge state={voiceState} />
      </CardHeader>

      <CardContent className="pt-6">
        <div className="flex flex-col items-center rounded-2xl border border-slate-200/70 bg-slate-50/60 px-6 py-8 text-center">
          <VoiceOrb voiceState={voiceState} />

          <h4 className="mt-5 font-display text-base font-semibold text-slate-900">
            {meta.label}
          </h4>
          <p className="mt-1 max-w-md text-sm text-slate-500">
            {meta.description}
          </p>

          {voiceState === VOICE_STATES.ERROR && errorMessage && (
            <div className="mt-4 flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2 text-xs font-medium text-rose-700">
              <AlertCircle className="h-4 w-4 shrink-0" />
              <span>{errorMessage}</span>
            </div>
          )}

          {/* Primary Controls */}
          <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
            <Button
              variant="teal"
              size="lg"
              onClick={onStartSession}
              disabled={
                voiceState === VOICE_STATES.CONNECTING ||
                voiceState === VOICE_STATES.THINKING ||
                voiceState === VOICE_STATES.SPEAKING
              }
              className="min-w-[190px]"
            >
              <Mic className="h-4 w-4" />
              <span>{primaryButtonLabel}</span>
            </Button>

            {isSessionActive && (
              <>
                <Button
                  variant="outline"
                  size="lg"
                  onClick={onToggleMute}
                  aria-pressed={isMuted}
                >
                  {isMuted ? (
                    <>
                      <MicOff className="h-4 w-4 text-rose-600" />
                      <span>Unmute</span>
                    </>
                  ) : (
                    <>
                      <Mic className="h-4 w-4 text-slate-600" />
                      <span>Mute</span>
                    </>
                  )}
                </Button>

                <Button
                  variant="outline"
                  size="lg"
                  onClick={onEndSession}
                  className="border-rose-200 text-rose-700 hover:bg-rose-50 hover:text-rose-800"
                >
                  <PhoneOff className="h-4 w-4" />
                  <span>End</span>
                </Button>
              </>
            )}
          </div>
        </div>

        {/* UI State Preview Strip for Frontend Foundation */}
        {onSelectVoiceState && (
          <div className="mt-5 flex flex-col gap-2.5 border-t border-slate-100 pt-4 sm:flex-row sm:items-center sm:justify-between">
            <span className="text-xs font-medium text-slate-500">
              Preview Voice State:
            </span>
            <div className="flex flex-wrap gap-1.5">
              {STATE_ORDER.map((stateKey) => {
                const isSelected = voiceState === stateKey
                const stateMeta = VOICE_STATE_META[stateKey]
                return (
                  <button
                    key={stateKey}
                    type="button"
                    onClick={() => onSelectVoiceState(stateKey)}
                    className={cn(
                      'rounded-lg px-2.5 py-1 text-xs font-medium transition-colors cursor-pointer',
                      isSelected
                        ? 'bg-slate-900 text-white'
                        : 'bg-slate-100 text-slate-600 hover:bg-slate-200/80 hover:text-slate-900'
                    )}
                  >
                    {stateMeta.label}
                  </button>
                )
              })}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
