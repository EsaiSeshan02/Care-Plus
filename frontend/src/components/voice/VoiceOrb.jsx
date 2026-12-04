import { motion } from 'motion/react'
import { AlertCircle, Loader2, Mic, MicOff, Sparkles, Volume2, WifiOff } from 'lucide-react'
import { VOICE_STATES } from '@/services/voiceService'
import { cn } from '@/lib/utils'

function OrbIcon({ voiceState }) {
<<<<<<< HEAD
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
=======
  const base = 'size-11 transition-colors duration-300'
  switch (voiceState) {
    case VOICE_STATES.REQUESTING_MICROPHONE:
    case VOICE_STATES.CONNECTING:
      return <Loader2 strokeWidth={1.4} className={cn(base, 'animate-spin text-ember-soft motion-reduce:animate-none')} />
    case VOICE_STATES.THINKING:
      return <Sparkles strokeWidth={1.4} className={cn(base, 'text-ember-soft')} />
    case VOICE_STATES.SPEAKING:
      return <Volume2 strokeWidth={1.4} className={cn(base, 'text-ember-soft')} />
    case VOICE_STATES.MUTED:
      return <MicOff strokeWidth={1.4} className={cn(base, 'text-alert')} />
    case VOICE_STATES.ERROR:
      return <AlertCircle strokeWidth={1.4} className={cn(base, 'text-alert')} />
    case VOICE_STATES.DISCONNECTED:
      return <WifiOff strokeWidth={1.4} className={cn(base, 'text-dust')} />
    case VOICE_STATES.LISTENING:
      return <Mic strokeWidth={1.4} className={cn(base, 'text-ember-soft')} />
    default:
      return <Mic strokeWidth={1.4} className={cn(base, 'text-cream/80')} />
  }
}

/**
 * The microphone. A large circular button wrapped in thin rings that
 * pulse, rotate or settle depending on the voice state.
 */
export function VoiceOrb({ voiceState, isMuted, ariaLabel, disabled, onPress }) {
  const pulsing = voiceState === VOICE_STATES.LISTENING || voiceState === VOICE_STATES.SPEAKING
  const orbiting =
    voiceState === VOICE_STATES.REQUESTING_MICROPHONE ||
    voiceState === VOICE_STATES.CONNECTING ||
    voiceState === VOICE_STATES.THINKING
  const active = pulsing || orbiting
  const error = voiceState === VOICE_STATES.ERROR
  const off = voiceState === VOICE_STATES.DISCONNECTED
  const ringColor = error ? 'border-alert/50' : 'border-ember/45'

  return (
    <div className="relative grid size-[272px] place-items-center sm:size-[340px]">
      {/* Resting rings */}
      <span
        className={cn(
          'absolute inset-0 rounded-full border transition-opacity duration-500',
          off ? 'opacity-30' : 'opacity-100',
          error ? 'border-alert/25' : 'border-line'
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        )}
      />
      <span
        className={cn(
<<<<<<< HEAD
          'absolute inset-[12%] rounded-full border transition-colors duration-300',
          error ? 'border-red-300' : 'border-sky-300/70'
        )}
      />

=======
          'absolute inset-[11%] rounded-full border transition-opacity duration-500',
          off ? 'opacity-30' : 'opacity-100',
          error ? 'border-alert/35' : 'border-white/[0.16]'
        )}
      />

      {/* Outward pulses while the channel is open */}
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
      {pulsing &&
        [0, 1].map((i) => (
          <motion.span
            key={i}
<<<<<<< HEAD
            className={cn(
              'absolute inset-[20%] rounded-full border-2',
              voiceState === VOICE_STATES.SPEAKING ? 'border-teal/50' : 'border-primary/50'
            )}
            initial={{ scale: 1, opacity: 0 }}
            animate={{ scale: [1, 1.45], opacity: [0.55, 0] }}
            transition={{
              duration: voiceState === VOICE_STATES.SPEAKING ? 1.8 : 2.4,
              delay: i * 0.9,
=======
            className={cn('absolute inset-[22%] rounded-full border', ringColor)}
            initial={{ scale: 1, opacity: 0 }}
            animate={{ scale: [1, 1.55], opacity: [0.55, 0] }}
            transition={{
              duration: voiceState === VOICE_STATES.SPEAKING ? 1.9 : 2.8,
              delay: i * (voiceState === VOICE_STATES.SPEAKING ? 0.95 : 1.4),
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
              repeat: Infinity,
              ease: 'easeOut',
            }}
          />
        ))}

<<<<<<< HEAD
      {orbiting && (
        <motion.svg
          viewBox="0 0 100 100"
          className="absolute inset-[12%] size-[76%]"
          animate={{ rotate: 360 }}
          transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
=======
      {/* Orbiting arc while connecting or thinking */}
      {orbiting && (
        <motion.svg
          viewBox="0 0 100 100"
          className="absolute inset-[11%] size-[78%]"
          animate={{ rotate: 360 }}
          transition={{
            duration: voiceState === VOICE_STATES.CONNECTING ? 1.8 : 3.2,
            repeat: Infinity,
            ease: 'linear',
          }}
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        >
          <circle
            cx="50"
            cy="50"
<<<<<<< HEAD
            r="49"
            fill="none"
            stroke="#0284C7"
            strokeWidth="1.5"
            strokeLinecap="round"
            strokeDasharray="65 245"
=======
            r="49.4"
            fill="none"
            stroke="#E8743B"
            strokeWidth="0.7"
            strokeLinecap="round"
            strokeDasharray="70 241"
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
          />
        </motion.svg>
      )}

      <button
        type="button"
        onClick={onPress}
        disabled={disabled}
        aria-label={ariaLabel}
        className={cn(
<<<<<<< HEAD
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
=======
          'relative z-10 grid size-[168px] cursor-pointer place-items-center rounded-full border outline-none transition-all duration-500 sm:size-[188px]',
          'bg-[radial-gradient(circle_at_50%_28%,#2c1d14_0%,#17120f_58%,#0e0c0a_100%)]',
          'shadow-[inset_0_1px_0_rgb(255_255_255/0.09)]',
          'focus-visible:ring-2 focus-visible:ring-ember focus-visible:ring-offset-[6px] focus-visible:ring-offset-obsidian',
          'disabled:cursor-default',
          error
            ? 'border-alert/60 shadow-[0_0_90px_-20px_rgb(239_106_91/0.55),inset_0_1px_0_rgb(255_255_255/0.09)]'
            : active
              ? 'border-ember/60 shadow-[0_0_100px_-16px_rgb(232_116_59/0.6),inset_0_1px_0_rgb(255_255_255/0.09)]'
              : off
                ? 'border-white/10 opacity-70'
                : 'border-white/[0.18] hover:border-ember/60 hover:shadow-[0_0_80px_-24px_rgb(232_116_59/0.5),inset_0_1px_0_rgb(255_255_255/0.09)]'
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        )}
      >
        <OrbIcon voiceState={voiceState} />
      </button>

      {isMuted && active && (
<<<<<<< HEAD
        <span className="absolute bottom-[16%] right-[16%] z-20 grid size-8 place-items-center rounded-full border border-red-200 bg-white text-emergency shadow-sm">
=======
        <span className="absolute bottom-[19%] right-[19%] z-20 grid size-9 place-items-center rounded-full border border-white/15 bg-obsidian text-alert">
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
          <MicOff className="size-4" aria-hidden="true" />
          <span className="sr-only">Microphone muted</span>
        </span>
      )}
    </div>
  )
}
