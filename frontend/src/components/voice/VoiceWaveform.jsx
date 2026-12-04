import { motion } from 'motion/react'
import { VOICE_STATES } from '@/services/voiceService'
import { cn } from '@/lib/utils'

<<<<<<< HEAD
const BAR_COUNT = 37
const MAX_HEIGHT = 80
const MIN_HEIGHT = 6

=======
const BAR_COUNT = 47
const MAX_HEIGHT = 112
const MIN_HEIGHT = 4

// Deterministic pseudo-random shape so the waveform looks organic but never changes between renders.
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
const BARS = Array.from({ length: BAR_COUNT }, (_, i) => {
  const x = (i - (BAR_COUNT - 1) / 2) / ((BAR_COUNT - 1) / 2)
  const envelope = Math.pow(Math.cos((x * Math.PI) / 2), 1.4)
  const noise = Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1
  return {
    height: MIN_HEIGHT + envelope * (0.35 + 0.65 * noise) * (MAX_HEIGHT - MIN_HEIGHT),
<<<<<<< HEAD
    duration: 0.7 + noise * 0.8,
    delay: (i % 9) * 0.06,
=======
    duration: 0.7 + noise * 0.9,
    delay: (i % 9) * 0.07,
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    rank: i,
  }
})

<<<<<<< HEAD
=======
/**
 * Edge-to-edge waveform that runs behind the microphone.
 * The orb covers its centre, so the bars appear to pass behind it.
 */
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
export function VoiceWaveform({ voiceState, isMuted = false, className }) {
  const listening = voiceState === VOICE_STATES.LISTENING && !isMuted
  const speaking = voiceState === VOICE_STATES.SPEAKING
  const thinking = voiceState === VOICE_STATES.THINKING
<<<<<<< HEAD
  const connecting = voiceState === VOICE_STATES.CONNECTING
  const error = voiceState === VOICE_STATES.ERROR

  const barColor = error
    ? 'bg-emergency'
    : speaking
      ? 'bg-teal'
      : listening || thinking || connecting
        ? 'bg-primary'
        : 'bg-sky-200'

  const restingOpacity = error ? 0.35 : 0.6
=======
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
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

  return (
    <div
      aria-hidden="true"
      className={cn(
<<<<<<< HEAD
        'flex h-24 items-center justify-between [mask-image:linear-gradient(to_right,transparent,black_20%,black_80%,transparent)]',
=======
        'flex h-[120px] items-center justify-between [mask-image:linear-gradient(to_right,transparent,black_22%,black_78%,transparent)]',
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        className
      )}
    >
      {BARS.map((bar) => {
        let animate
        let transition

        if (listening) {
<<<<<<< HEAD
          animate = { scaleY: [0.3, 1, 0.35, 0.8, 0.3], opacity: 0.9 }
          transition = { duration: bar.duration * 1.4, delay: bar.delay, repeat: Infinity, ease: 'easeInOut' }
=======
          animate = { scaleY: [0.25, 1, 0.3, 0.8, 0.25], opacity: 0.9 }
          transition = { duration: bar.duration * 1.6, delay: bar.delay, repeat: Infinity, ease: 'easeInOut' }
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        } else if (speaking) {
          animate = { scaleY: [0.4, 1, 0.5, 1, 0.4], opacity: 1 }
          transition = { duration: bar.duration, delay: bar.delay, repeat: Infinity, ease: 'easeInOut' }
        } else if (thinking || connecting) {
<<<<<<< HEAD
          animate = { scaleY: [0.2, 0.6, 0.2], opacity: [0.35, 0.85, 0.35] }
          transition = {
            duration: 1.5,
            delay: (bar.rank / BAR_COUNT) * 1.4,
=======
          animate = { scaleY: [0.15, 0.55, 0.15], opacity: [0.25, 0.8, 0.25] }
          transition = {
            duration: connecting ? 1.8 : 1.4,
            delay: (bar.rank / BAR_COUNT) * (connecting ? 1.8 : 1.4),
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
            repeat: Infinity,
            ease: 'easeInOut',
          }
        } else {
<<<<<<< HEAD
          animate = { scaleY: 0.26, opacity: restingOpacity }
          transition = { duration: 0.4, ease: 'easeOut' }
=======
          animate = { scaleY: 0.24, opacity: restingOpacity }
          transition = { duration: 0.5, ease: 'easeOut' }
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        }

        return (
          <motion.span
            key={bar.rank}
<<<<<<< HEAD
            className={cn('w-[3px] origin-center rounded-full', barColor)}
            style={{ height: bar.height }}
            initial={{ scaleY: 0.26, opacity: restingOpacity }}
=======
            className={cn('w-[2px] origin-center rounded-full', barColor)}
            style={{ height: bar.height }}
            initial={{ scaleY: 0.24, opacity: restingOpacity }}
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
            animate={animate}
            transition={transition}
          />
        )
      })}
    </div>
  )
}
