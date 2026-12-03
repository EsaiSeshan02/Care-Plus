import { motion } from 'motion/react'
import { AlertCircle, Loader2, Mic, MicOff, Sparkles, Volume2, WifiOff } from 'lucide-react'
import { VOICE_STATES } from '@/services/voiceService'
import { cn } from '@/lib/utils'

function OrbIcon({ voiceState }) {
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
        )}
      />
      <span
        className={cn(
          'absolute inset-[11%] rounded-full border transition-opacity duration-500',
          off ? 'opacity-30' : 'opacity-100',
          error ? 'border-alert/35' : 'border-white/[0.16]'
        )}
      />

      {/* Outward pulses while the channel is open */}
      {pulsing &&
        [0, 1].map((i) => (
          <motion.span
            key={i}
            className={cn('absolute inset-[22%] rounded-full border', ringColor)}
            initial={{ scale: 1, opacity: 0 }}
            animate={{ scale: [1, 1.55], opacity: [0.55, 0] }}
            transition={{
              duration: voiceState === VOICE_STATES.SPEAKING ? 1.9 : 2.8,
              delay: i * (voiceState === VOICE_STATES.SPEAKING ? 0.95 : 1.4),
              repeat: Infinity,
              ease: 'easeOut',
            }}
          />
        ))}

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
        >
          <circle
            cx="50"
            cy="50"
            r="49.4"
            fill="none"
            stroke="#E8743B"
            strokeWidth="0.7"
            strokeLinecap="round"
            strokeDasharray="70 241"
          />
        </motion.svg>
      )}

      <button
        type="button"
        onClick={onPress}
        disabled={disabled}
        aria-label={ariaLabel}
        className={cn(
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
        )}
      >
        <OrbIcon voiceState={voiceState} />
      </button>

      {isMuted && active && (
        <span className="absolute bottom-[19%] right-[19%] z-20 grid size-9 place-items-center rounded-full border border-white/15 bg-obsidian text-alert">
          <MicOff className="size-4" aria-hidden="true" />
          <span className="sr-only">Microphone muted</span>
        </span>
      )}
    </div>
  )
}
