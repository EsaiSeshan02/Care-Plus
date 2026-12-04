import { motion } from 'motion/react'
import { AlertCircle, Loader2, Mic, MicOff, Sparkles, Volume2, WifiOff } from 'lucide-react'
import { VOICE_STATES } from '@/services/voiceService'
import { cn } from '@/lib/utils'

function OrbIcon({ voiceState }) {
  const base = 'size-9 transition-colors duration-200'
  switch (voiceState) {
    case VOICE_STATES.CONNECTING:
      return <Loader2 strokeWidth={1.8} className={cn(base, 'animate-spin text-primary motion-reduce:animate-none')} />
    case VOICE_STATES.THINKING:
      return <Sparkles strokeWidth={1.8} className={cn(base, 'text-primary')} />
    case VOICE_STATES.SPEAKING:
      return <Volume2 strokeWidth={1.8} className={cn(base, 'text-teal')} />
    case VOICE_STATES.ERROR:
      return <AlertCircle strokeWidth={1.8} className={cn(base, 'text-emergency')} />
    case VOICE_STATES.DISCONNECTED:
      return <WifiOff strokeWidth={1.8} className={cn(base, 'text-slate-400')} />
    case VOICE_STATES.LISTENING:
      return <Mic strokeWidth={1.8} className={cn(base, 'text-white')} />
    default:
      return <Mic strokeWidth={1.8} className={cn(base, 'text-primary')} />
  }
}

export function VoiceOrb({ voiceState, isMuted, ariaLabel, disabled, onPress }) {
  const pulsing = voiceState === VOICE_STATES.LISTENING || voiceState === VOICE_STATES.SPEAKING
  const orbiting = voiceState === VOICE_STATES.CONNECTING || voiceState === VOICE_STATES.THINKING
  const active = pulsing || orbiting
  const error = voiceState === VOICE_STATES.ERROR
  const listening = voiceState === VOICE_STATES.LISTENING

  return (
    <div className="relative grid size-48 place-items-center sm:size-56">
      <span
        className={cn(
          'absolute inset-0 rounded-full border transition-colors duration-300',
          error ? 'border-red-200' : 'border-sky-200'
        )}
      />
      <span
        className={cn(
          'absolute inset-[12%] rounded-full border transition-colors duration-300',
          error ? 'border-red-300' : 'border-sky-300/70'
        )}
      />

      {pulsing &&
        [0, 1].map((i) => (
          <motion.span
            key={i}
            className={cn(
              'absolute inset-[20%] rounded-full border-2',
              voiceState === VOICE_STATES.SPEAKING ? 'border-teal/50' : 'border-primary/50'
            )}
            initial={{ scale: 1, opacity: 0 }}
            animate={{ scale: [1, 1.45], opacity: [0.55, 0] }}
            transition={{
              duration: voiceState === VOICE_STATES.SPEAKING ? 1.8 : 2.4,
              delay: i * 0.9,
              repeat: Infinity,
              ease: 'easeOut',
            }}
          />
        ))}

      {orbiting && (
        <motion.svg
          viewBox="0 0 100 100"
          className="absolute inset-[12%] size-[76%]"
          animate={{ rotate: 360 }}
          transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
        >
          <circle
            cx="50"
            cy="50"
            r="49"
            fill="none"
            stroke="#0284C7"
            strokeWidth="1.5"
            strokeLinecap="round"
            strokeDasharray="65 245"
          />
        </motion.svg>
      )}

      <button
        type="button"
        onClick={onPress}
        disabled={disabled}
        aria-label={ariaLabel}
        className={cn(
          'relative z-10 grid size-28 cursor-pointer place-items-center rounded-full border-2 shadow-md outline-none transition-all duration-200 sm:size-32',
          'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-4 focus-visible:ring-offset-white',
          'disabled:cursor-not-allowed disabled:opacity-60',
          error
            ? 'border-red-300 bg-red-50'
            : listening
              ? 'border-primary bg-primary shadow-lg shadow-sky-200'
              : active
                ? 'border-teal bg-emerald-50 shadow-lg shadow-emerald-100'
                : 'border-sky-200 bg-white hover:border-primary hover:bg-sky-50'
        )}
      >
        <OrbIcon voiceState={voiceState} />
      </button>

      {isMuted && active && (
        <span className="absolute bottom-[16%] right-[16%] z-20 grid size-8 place-items-center rounded-full border border-red-200 bg-white text-emergency shadow-sm">
          <MicOff className="size-4" aria-hidden="true" />
          <span className="sr-only">Microphone muted</span>
        </span>
      )}
    </div>
  )
}
