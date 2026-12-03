import { motion } from 'motion/react'
import { PillButton } from '@/components/ui/PillButton'
import { FloatingLabel } from '@/components/ui/FloatingLabel'
import { Serif } from '@/components/ui/Serif'

const container = {
  hidden: {},
  show: { transition: { staggerChildren: 0.12, delayChildren: 0.1 } },
}

const rise = {
  hidden: { opacity: 0, y: 26, filter: 'blur(10px)' },
  show: { opacity: 1, y: 0, filter: 'blur(0px)', transition: { duration: 0.9, ease: [0.22, 1, 0.36, 1] } },
}

const fade = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { duration: 0.8, ease: 'easeOut' } },
}

function Frame() {
  return (
    <div aria-hidden="true" className="pointer-events-none absolute inset-0 border border-ember/60">
      {['-left-1 -top-1', '-right-1 -top-1', '-bottom-1 -left-1', '-bottom-1 -right-1'].map((pos) => (
        <span key={pos} className={`absolute size-2 bg-ember ${pos}`} />
      ))}
    </div>
  )
}

export function Hero() {
  return (
    <section
      id="home"
      className="grain relative isolate flex min-h-[min(100svh,900px)] items-center overflow-hidden border-b border-line pb-24 pt-32 sm:pb-32"
    >
      <div aria-hidden="true" className="hero-glow absolute inset-x-0 bottom-0 -z-10 h-[62%]" />

      <motion.div
        variants={container}
        initial="hidden"
        animate="show"
        className="mx-auto w-full max-w-6xl px-5 text-center sm:px-8"
      >
        <div className="relative mx-auto max-w-4xl px-5 py-12 sm:px-14 sm:py-[72px]">
          <Frame />

          <h1 className="bg-linear-to-b from-cream from-45% to-peach bg-clip-text text-[clamp(2.75rem,8.4vw,6.75rem)] font-medium leading-[1.02] tracking-[-0.045em] text-transparent">
            <motion.span variants={rise} className="block">
              Your Clinic.
            </motion.span>
            <motion.span variants={rise} className="block">
              <Serif gradient className="text-[1.1em] leading-[0.95] tracking-[-0.02em]">
                Always Listening.
              </Serif>
            </motion.span>
          </h1>

          <motion.p
            variants={fade}
            className="mx-auto mt-7 max-w-xl text-pretty text-[15px] leading-relaxed text-sand sm:text-base"
          >
            An intelligent voice receptionist that answers patient questions, manages appointments,
            and keeps your clinic connected.
          </motion.p>

          <motion.div
            variants={fade}
            className="mt-9 flex flex-wrap justify-center gap-x-10 gap-y-6 md:mt-0 md:block"
          >
            <FloatingLabel tone="ember" cursor="right" className="md:absolute md:-left-6 md:top-[56%] xl:-left-14">
              AI Powered
            </FloatingLabel>
            <FloatingLabel tone="cream" className="md:absolute md:-right-6 md:top-[15%] xl:-right-12">
              Available 24/7
            </FloatingLabel>
            <FloatingLabel tone="butter" className="md:absolute md:-bottom-5 md:right-[19%]">
              Smart Scheduling
            </FloatingLabel>
          </motion.div>
        </div>

        <motion.div
          variants={fade}
          className="mt-14 flex flex-col items-center justify-center gap-6 sm:flex-row sm:gap-9"
        >
          <PillButton href="#voice-agent">Start Conversation</PillButton>
          <a
            href="#capabilities"
            className="rounded-sm text-sm text-sand underline decoration-white/20 decoration-1 underline-offset-[6px] outline-none transition-colors hover:text-cream hover:decoration-ember focus-visible:ring-2 focus-visible:ring-ember focus-visible:ring-offset-4 focus-visible:ring-offset-obsidian"
          >
            Explore Features
          </a>
        </motion.div>
      </motion.div>
    </section>
  )
}
