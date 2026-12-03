import { motion } from 'motion/react'
import { VOICE_STATES } from '@/services/voiceService'
import { cn } from '@/lib/utils'

const BAR_COUNT = 47
const MAX_HEIGHT = 112
const MIN_HEIGHT = 4

// Deterministic pseudo-random shape so the waveform looks organic but never changes between renders.
const BARS = Array.from({ length: BAR_COUNT }, (_, i) => {
  const x = (i - (BAR_COUNT - 1) / 2) / ((BAR_COUNT - 1) / 2)
  const envelope = Math.pow(Math.cos((x * Math.PI) / 2), 1.4)
  const noise = Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1
  return {
    height: MIN_HEIGHT + envelope * (0.35 + 0.65 * noise) * (MAX_HEIGHT - MIN_HEIGHT),
    duration: 0.7 + noise * 0.9,
    delay: (i % 9) * 0.07,
    rank: i,
  }
})

/**
 * Edge-to-edge waveform that runs behind the microphone.
 * The orb covers its centre, so the bars appear to pass behind it.
 */
export function VoiceWaveform({ voiceState, isMuted = false, className }) {
  const listening = voiceState === VOICE_STATES.LISTENING && !isMuted
  const speaking = voiceState === VOICE_STATES.SPEAKING
  const thinking = voiceState === VOICE_STATES.THINKING
  const connecting =
    voiceState === VOICE_STATES.CONNECTING ||
    voiceState === VOICE_STATES.REQUESTING_MICROPHONE
  const error = voiceState === VOICE_STATES.ERROR
  const off = voiceState === VOICE_STATES.DISCONNECTED || voiceState === VOICE_STATES.MUTED

  const barColor = error
    ? 'bg-alert'
    : speaking
      ? 'bg-ember-soft'
      : listening || thinking || connecting
        ? 'bg-ember'
        : 'bg-cream'

  const restingOpacity = error ? 0.3 : off ? 0.12 : 0.24

  return (
    <div
      aria-hidden="true"
      className={cn(
        'flex h-[120px] items-center justify-between [mask-image:linear-gradient(to_right,transparent,black_22%,black_78%,transparent)]',
        className
      )}
    >
      {BARS.map((bar) => {
        let animate
        let transition

        if (listening) {
          animate = { scaleY: [0.25, 1, 0.3, 0.8, 0.25], opacity: 0.9 }
          transition = { duration: bar.duration * 1.6, delay: bar.delay, repeat: Infinity, ease: 'easeInOut' }
        } else if (speaking) {
          animate = { scaleY: [0.4, 1, 0.5, 1, 0.4], opacity: 1 }
          transition = { duration: bar.duration, delay: bar.delay, repeat: Infinity, ease: 'easeInOut' }
        } else if (thinking || connecting) {
          animate = { scaleY: [0.15, 0.55, 0.15], opacity: [0.25, 0.8, 0.25] }
          transition = {
            duration: connecting ? 1.8 : 1.4,
            delay: (bar.rank / BAR_COUNT) * (connecting ? 1.8 : 1.4),
            repeat: Infinity,
            ease: 'easeInOut',
          }
        } else {
          animate = { scaleY: 0.24, opacity: restingOpacity }
          transition = { duration: 0.5, ease: 'easeOut' }
        }

        return (
          <motion.span
            key={bar.rank}
            className={cn('w-[2px] origin-center rounded-full', barColor)}
            style={{ height: bar.height }}
            initial={{ scaleY: 0.24, opacity: restingOpacity }}
            animate={animate}
            transition={transition}
          />
        )
      })}
    </div>
  )
}
