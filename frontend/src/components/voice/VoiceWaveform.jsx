import { motion } from 'motion/react'
import { VOICE_STATES } from '@/services/voiceService'
import { cn } from '@/lib/utils'

const BAR_COUNT = 37
const MAX_HEIGHT = 80
const MIN_HEIGHT = 6

const BARS = Array.from({ length: BAR_COUNT }, (_, i) => {
  const x = (i - (BAR_COUNT - 1) / 2) / ((BAR_COUNT - 1) / 2)
  const envelope = Math.pow(Math.cos((x * Math.PI) / 2), 1.4)
  const noise = Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1
  return {
    height: MIN_HEIGHT + envelope * (0.35 + 0.65 * noise) * (MAX_HEIGHT - MIN_HEIGHT),
    duration: 0.7 + noise * 0.8,
    delay: (i % 9) * 0.06,
    rank: i,
  }
})

export function VoiceWaveform({ voiceState, isMuted = false, className }) {
  const listening = voiceState === VOICE_STATES.LISTENING && !isMuted
  const speaking = voiceState === VOICE_STATES.SPEAKING
  const thinking = voiceState === VOICE_STATES.THINKING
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

  return (
    <div
      aria-hidden="true"
      className={cn(
        'flex h-24 items-center justify-between [mask-image:linear-gradient(to_right,transparent,black_20%,black_80%,transparent)]',
        className
      )}
    >
      {BARS.map((bar) => {
        let animate
        let transition

        if (listening) {
          animate = { scaleY: [0.3, 1, 0.35, 0.8, 0.3], opacity: 0.9 }
          transition = { duration: bar.duration * 1.4, delay: bar.delay, repeat: Infinity, ease: 'easeInOut' }
        } else if (speaking) {
          animate = { scaleY: [0.4, 1, 0.5, 1, 0.4], opacity: 1 }
          transition = { duration: bar.duration, delay: bar.delay, repeat: Infinity, ease: 'easeInOut' }
        } else if (thinking || connecting) {
          animate = { scaleY: [0.2, 0.6, 0.2], opacity: [0.35, 0.85, 0.35] }
          transition = {
            duration: 1.5,
            delay: (bar.rank / BAR_COUNT) * 1.4,
            repeat: Infinity,
            ease: 'easeInOut',
          }
        } else {
          animate = { scaleY: 0.26, opacity: restingOpacity }
          transition = { duration: 0.4, ease: 'easeOut' }
        }

        return (
          <motion.span
            key={bar.rank}
            className={cn('w-[3px] origin-center rounded-full', barColor)}
            style={{ height: bar.height }}
            initial={{ scaleY: 0.26, opacity: restingOpacity }}
            animate={animate}
            transition={transition}
          />
        )
      })}
    </div>
  )
}
