<<<<<<< HEAD
import { CalendarCheck, Clock, MessageSquareHeart, PhoneCall, ShieldCheck, Stethoscope } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { DEFAULT_CLINIC_PLACEHOLDERS } from '@/lib/site'

export function Hero({ clinicInfo, doctorCount = 0, serviceCount = 0 }) {
  const clinicName = clinicInfo?.name || DEFAULT_CLINIC_PLACEHOLDERS.name
  const intro = clinicInfo?.introduction || DEFAULT_CLINIC_PLACEHOLDERS.introduction
  const openingHours = clinicInfo?.opening_hours || DEFAULT_CLINIC_PLACEHOLDERS.openingHours

  return (
    <section
      id="home"
      className="relative overflow-hidden border-b border-slate-200 bg-gradient-to-b from-sky-50 via-white to-slate-50 py-14 sm:py-20"
    >
      <div className="mx-auto grid max-w-7xl items-center gap-12 px-4 sm:px-6 lg:grid-cols-12 lg:px-8">
        <div className="lg:col-span-7">
          <div className="inline-flex items-center gap-2 rounded-full border border-sky-200 bg-white px-3.5 py-1.5 text-xs font-semibold text-secondary shadow-xs">
            <ShieldCheck className="size-4 text-teal" aria-hidden="true" />
            <span>Patient-Centered Outpatient Care &amp; Digital Reception</span>
          </div>

          <h1 className="mt-5 font-display text-4xl font-extrabold tracking-tight text-secondary sm:text-5xl lg:text-[3.25rem] lg:leading-[1.12]">
            Welcome to <span className="text-primary">{clinicName}</span>.
            <span className="mt-1 block text-slate-800">Trusted care, clear scheduling.</span>
          </h1>

          <p className="mt-5 max-w-2xl text-base leading-relaxed text-slate-600 sm:text-lg">
            {intro}
          </p>

          <div className="mt-8 flex flex-wrap items-center gap-3.5">
            <Button asChild size="lg">
              <a href="#appointments">
                <CalendarCheck className="size-5" aria-hidden="true" />
                Book an Appointment
              </a>
            </Button>
            <Button asChild variant="outline" size="lg">
              <a href="#virtual-receptionist">
                <MessageSquareHeart className="size-5 text-primary" aria-hidden="true" />
                Ask Virtual Receptionist
              </a>
            </Button>
          </div>

          <dl className="mt-10 grid grid-cols-1 gap-4 border-t border-slate-200 pt-7 sm:grid-cols-3">
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <dt className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                <Stethoscope className="size-4 text-primary" aria-hidden="true" />
                Specialists
              </dt>
              <dd className="mt-1.5 text-xl font-bold text-secondary">
                {doctorCount > 0 ? `${doctorCount} Active Doctors` : 'Clinic Directory'}
              </dd>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <dt className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                <CalendarCheck className="size-4 text-teal" aria-hidden="true" />
                Consultations
              </dt>
              <dd className="mt-1.5 text-xl font-bold text-secondary">
                {serviceCount > 0 ? `${serviceCount} Services` : 'Verified Slots'}
              </dd>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
              <dt className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                <Clock className="size-4 text-primary" aria-hidden="true" />
                Clinic Hours
              </dt>
              <dd className="mt-1.5 text-sm font-semibold text-slate-800">{openingHours}</dd>
            </div>
          </dl>
        </div>

        {/* Clean hospital reception illustration card */}
        <div className="lg:col-span-5">
          <div className="rounded-2xl border border-sky-100 bg-white p-6 shadow-md sm:p-8">
            <div className="flex items-center justify-between border-b border-slate-100 pb-4">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-primary">Care Plus Desk</p>
                <h2 className="mt-1 text-xl font-bold text-secondary">How We Can Help You Today</h2>
              </div>
              <span className="grid size-12 place-items-center rounded-xl bg-sky-50 text-primary">
                <PhoneCall className="size-6" aria-hidden="true" />
              </span>
            </div>

            <ul className="mt-5 space-y-3.5 text-sm text-slate-700">
              <li className="flex items-start gap-3 rounded-xl bg-slate-50 p-3.5">
                <span className="mt-0.5 grid size-6 shrink-0 place-items-center rounded-full bg-primary text-xs font-bold text-white">
                  1
                </span>
                <div>
                  <p className="font-semibold text-secondary">Find the Right Doctor &amp; Department</p>
                  <p className="mt-0.5 text-slate-600">
                    Review specialist qualifications, working days, and consultation timings.
                  </p>
                </div>
              </li>
              <li className="flex items-start gap-3 rounded-xl bg-slate-50 p-3.5">
                <span className="mt-0.5 grid size-6 shrink-0 place-items-center rounded-full bg-teal text-xs font-bold text-white">
                  2
                </span>
                <div>
                  <p className="font-semibold text-secondary">Check Live Slot Availability</p>
                  <p className="mt-0.5 text-slate-600">
                    See open appointment times directly from our clinic schedule before booking.
                  </p>
                </div>
              </li>
              <li className="flex items-start gap-3 rounded-xl bg-slate-50 p-3.5">
                <span className="mt-0.5 grid size-6 shrink-0 place-items-center rounded-full bg-secondary text-xs font-bold text-white">
                  3
                </span>
                <div>
                  <p className="font-semibold text-secondary">Voice &amp; Chat Reception Desk</p>
                  <p className="mt-0.5 text-slate-600">
                    Book, reschedule, cancel, or ask clinic questions in natural language.
                  </p>
                </div>
              </li>
            </ul>

            <div className="mt-6 rounded-xl border border-red-200 bg-emergency-soft p-4 text-xs leading-relaxed text-red-900">
              <strong className="font-semibold text-emergency">Medical Emergency Notice:</strong>{' '}
              For chest pain, severe breathing difficulty, or urgent trauma, do not wait for an
              online appointment. Call emergency services or use our Emergency Contact section below.
            </div>
          </div>
        </div>
      </div>
=======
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
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    </section>
  )
}
